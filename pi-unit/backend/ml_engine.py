import os
import cv2
import numpy as np
import pickle
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
try:
    from sklearn.neighbors import NearestNeighbors
    from scipy.ndimage import gaussian_filter
except ImportError:
    # We might need to install these, but I'll assume they are needed for the logic
    pass

class AnomalyDetector:
    def __init__(self, model_path=None):
        self.memory_bank = None
        self.threshold = 5.0
        
        # Pi optimization: use CPU usually, but check for others
        self.device = torch.device('cpu')
        
        # Use the same backbone as laptop
        self.backbone = models.wide_resnet101_2(weights=models.Wide_ResNet101_2_Weights.IMAGENET1K_V1)
        self.backbone.to(self.device)
        self.backbone.eval()
        
        self.features = {}
        def get_hook(name):
            def hook(model, input, output):
                self.features[name] = output
            return hook
            
        self.backbone.layer2.register_forward_hook(get_hook('layer2'))
        self.backbone.layer3.register_forward_hook(get_hook('layer3'))
        
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def _embed(self, img):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        input_tensor = self.transform(pil_img).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            _ = self.backbone(input_tensor)
            
        f2 = self.features['layer2']
        f3 = self.features['layer3'] 
        f3_resized = torch.nn.functional.interpolate(f3, size=f2.shape[-2:], mode='bilinear', align_corners=False)
        features = torch.cat([f2, f3_resized], dim=1) 
        features = features.permute(0, 2, 3, 1).cpu().numpy()
        patches = features.reshape(-1, features.shape[-1])
        return patches, features.shape[1:]

    def _calculate_score(self, img):
        if self.memory_bank is None: return None
        patches, (h, w, c) = self._embed(img)
        from sklearn.neighbors import NearestNeighbors
        from scipy.ndimage import gaussian_filter
        
        distances, _ = self.nn.kneighbors(patches)
        score_map = distances.mean(axis=1).reshape(h, w)
        heatmap = cv2.resize(score_map, (224, 224))
        heatmap = gaussian_filter(heatmap, sigma=4)
        return heatmap

    def predict(self, image_path_or_img):
        if self.memory_bank is None:
            return {"score": 0.0, "is_anomaly": False}
            
        if isinstance(image_path_or_img, str):
            img = cv2.imread(image_path_or_img)
            if img is None: raise Exception("Cannot read image")
        else:
            img = image_path_or_img
            
        heatmap = self._calculate_score(img)
        from scipy.ndimage import gaussian_filter # Ensure available
        
        max_score = np.max(heatmap)
        is_anomaly = max_score > self.threshold
        
        # Generate Visualization (Heatmap + Box)
        heatmap_full = cv2.resize(heatmap, (img.shape[1], img.shape[0]))
        norm_map = heatmap_full / (self.threshold * 1.2)
        norm_map = np.clip(norm_map, 0, 1)
        heatmap_uint8 = (norm_map * 255).astype(np.uint8)
        heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        overlay = cv2.addWeighted(img, 0.6, heatmap_color, 0.4, 0)
        
        if is_anomaly:
            _, thresh = cv2.threshold(heatmap_full, self.threshold, 255, cv2.THRESH_BINARY)
            thresh = thresh.astype(np.uint8)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours:
                c = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 0, 255), 3)
                cv2.putText(overlay, f"DEFECT {max_score:.1f}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # Save result for frontend
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        res_dir = os.path.abspath(os.path.join(backend_dir, "../frontend/static/results"))
        os.makedirs(res_dir, exist_ok=True)
        heatmap_path = os.path.join(res_dir, "heatmap_latest.jpg")
        cv2.imwrite(heatmap_path, overlay)
        
        return {
            "score": float(max_score),
            "threshold": float(self.threshold),
            "is_anomaly": bool(is_anomaly),
            "heatmap_url": "/static/results/heatmap_latest.jpg"
        }

    def save_model(self, path):
        if self.memory_bank is not None:
            data = {"memory_bank": self.memory_bank, "threshold": self.threshold}
            with open(path, 'wb') as f:
                pickle.dump(data, f)

    def load_model(self, path):
        try:
            with open(path, 'rb') as f:
                data = pickle.load(f)
            if isinstance(data, dict):
                self.memory_bank = data.get("memory_bank")
                self.threshold = data.get("threshold", 5.0)
            from sklearn.neighbors import NearestNeighbors
            self.nn = NearestNeighbors(n_neighbors=3, algorithm='brute', metric='euclidean', n_jobs=1)
            self.nn.fit(self.memory_bank)
            print(f"[ENGINE] Model Loaded. Threshold: {self.threshold}")
            return True
        except Exception as e:
            print(f"[ENGINE] Load Error: {e}")
            return False