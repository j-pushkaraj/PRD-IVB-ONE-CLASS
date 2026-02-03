import os
import cv2
import numpy as np
import pickle
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from sklearn.neighbors import NearestNeighbors
from scipy.ndimage import gaussian_filter

# =========================================================
# USER ADDED: IMAGE QUALITY & ALIGNMENT TOOLS
# =========================================================
def image_quality_ok(img, blur_thresh=80):
    """Checks if image is too blurry."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
    return blur > blur_thresh

def align_to_reference(img, ref):
    """Aligns image to a reference using ORB features & Homography."""
    g1 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g2 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)

    orb = cv2.ORB_create(5000)
    k1, d1 = orb.detectAndCompute(g1, None)
    k2, d2 = orb.detectAndCompute(g2, None)

    if d1 is None or d2 is None: return None, False

    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    matches = bf.knnMatch(d1, d2, k=2)

    good = []
    for m, n in matches:
        if m.distance < 0.75 * n.distance:
            good.append(m)

    if len(good) < 20: return None, False

    src = np.float32([k1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([k2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)

    H, _ = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    if H is None: return None, False

    aligned = cv2.warpPerspective(img, H, (ref.shape[1], ref.shape[0]))
    return aligned, True

def cad_compare(aligned_img, cad_edge, threshold=500):
    """Compares edge map of aligned image to CAD drawing."""
    gray = cv2.cvtColor(aligned_img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 160)
    diff = cv2.absdiff(edges, cad_edge)
    score = np.sum(diff > 0)
    return score < threshold, score

# =========================================================
# CORE ML ENGINE (RESTORED & OPTIMIZED FOR FEW-SHOT)
# =========================================================
class AnomalyDetector:
    def __init__(self, model_path=None):
        self.memory_bank = None
        self.threshold = 5.0
        
        # Device Selection
        if torch.backends.mps.is_available():
             self.device = torch.device('mps')
        elif torch.cuda.is_available():
             self.device = torch.device('cuda')
        else:
             self.device = torch.device('cpu')
        
        # Backbone (Wide ResNet 101)
        self.backbone = models.wide_resnet101_2(weights=models.Wide_ResNet101_2_Weights.IMAGENET1K_V1)
        self.backbone.to(self.device)
        self.backbone.eval()
        
        # Feature Hooks
        self.features = {}
        def get_hook(name):
            def hook(model, input, output):
                self.features[name] = output
            return hook
            
        self.backbone.layer2.register_forward_hook(get_hook('layer2'))
        self.backbone.layer3.register_forward_hook(get_hook('layer3'))
        
        # Standard Transform
        self.transform = transforms.Compose([
            transforms.Resize((320, 320)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        
        # HYPER-AUGMENTATION (Required for 10-12 Image Goal)
        # This allows learning "invariance" from very few samples
        self.augment_transform = transforms.Compose([
            transforms.Resize((320, 320)),
            transforms.RandomRotation(degrees=45, fill=0),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomVerticalFlip(p=0.2), 
            transforms.RandomPerspective(distortion_scale=0.2, p=0.4),
            transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.1),
            transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1), shear=15),
            transforms.RandomGrayscale(p=0.1),
            transforms.GaussianBlur(kernel_size=(5, 9), sigma=(0.1, 5)),
            transforms.ToTensor(),
            transforms.Lambda(lambda x: x + 0.01 * torch.randn_like(x) if torch.rand(1).item() < 0.5 else x),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def _embed(self, img, augment=False):
        """Extract features from image."""
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        
        t = self.augment_transform if augment else self.transform
        input_tensor = t(pil_img).unsqueeze(0).to(self.device)
        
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
        patches, (h, w, c) = self._embed(img, augment=False)
        distances, _ = self.nn.kneighbors(patches)
        score_map = distances.mean(axis=1).reshape(h, w)
        heatmap = cv2.resize(score_map, (320, 320))
        heatmap = gaussian_filter(heatmap, sigma=4)
        return heatmap

    def train(self, data_dir, params, callback=None):
        print(f"Training 'Maximum Power' PatchCore on {data_dir}...")
        if callback: callback("Initializing Training...", 5)
        
        all_patches = []
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
        
        # CRITICAL: 50x Augmentation for Few-Shot Learning
        AUGMENTATIONS_PER_IMAGE = 50
        
        count = 0
        images = []
        for root, dirs, files in os.walk(data_dir):
            for file in files:
                if os.path.splitext(file)[1].lower() in valid_extensions and "test_" not in file:
                    path = os.path.join(root, file)
                    img = cv2.imread(path)
                    if img is not None:
                        # Optional: Check quality before adding?
                        if image_quality_ok(img):
                            images.append(img)
                            count += 1
                        else:
                            print(f"Skipping blurry image: {file}")

        if count == 0:
            return {"status": "error", "message": "No valid images found"}
            
        print(f"Extracting features from {count} images with {AUGMENTATIONS_PER_IMAGE}x Augmentation...")
        
        for i, img in enumerate(images):
            if callback:
                 percent = 10 + int(70 * (i / count))
                 callback(f"Processing Image {i+1}/{count} (Generating Variations...)", percent)

            # Base
            patches, _ = self._embed(img, augment=False)
            all_patches.append(patches)
            # Augmented (Generating synthetic data)
            for _ in range(AUGMENTATIONS_PER_IMAGE):
                patches_aug, _ = self._embed(img, augment=True)
                all_patches.append(patches_aug)
            
        training_features = np.concatenate(all_patches, axis=0)
        
        if callback: callback(f"Memory Bank: {training_features.shape[0]} patches. Subsampling...", 80)
        
        # Expanded Memory Bank (100k)
        n_samples = training_features.shape[0]
        sample_size = min(n_samples, 100000) 
        indices = np.random.choice(n_samples, sample_size, replace=False)
        self.memory_bank = training_features[indices]
        
        if callback: callback("Building Nearest Neighbor Index...", 85)
        self.nn = NearestNeighbors(n_neighbors=3, algorithm='kd_tree', metric='euclidean', n_jobs=-1)
        self.nn.fit(self.memory_bank)
        
        if callback: callback("Auto-Calibrating Threshold...", 90)
        max_scores = []
        for img in images:
            heatmap = self._calculate_score(img)
            max_scores.append(np.max(heatmap))
        
        if max_scores:
            mu = np.mean(max_scores)
            sigma = np.std(max_scores)
            self.threshold = mu + 3 * sigma
            if self.threshold < np.max(max_scores):
                 self.threshold = np.max(max_scores) * 1.01
        else:
            self.threshold = 5.0
        
        if callback: callback("Training Complete", 100)
        
        return {
            "status": "success", 
            "images_processed": count, 
            "model_type": "WideResNet101+HyperAugment",
            "threshold": float(self.threshold)
        }

    def predict(self, image_path):
        if self.memory_bank is None:
            raise Exception("Model not trained")
            
        img = cv2.imread(image_path)
        if img is None: raise Exception("Cannot read image")
        
        # Check Quality
        if not image_quality_ok(img):
            print("Warning: Input image is blurry")
        
        # ML Inference
        heatmap = self._calculate_score(img)
        max_score = np.max(heatmap)
        is_anomaly = max_score > self.threshold
        
        # Visualization (Restored)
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
            
            scale = max(img.shape[0], img.shape[1]) / 1000.0
            if scale < 1: scale = 1
            thickness = int(3 * scale)
            font_scale = 0.8 * scale
            
            if contours:
                c = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 0, 255), thickness)
                
                center_x, center_y = x + w//2, y + h//2
                start_pt = (max(0,center_x-int(40*scale)), max(0,center_y-int(40*scale)))
                cv2.arrowedLine(overlay, start_pt, (center_x, center_y), (0, 0, 255), thickness, tipLength=0.3)
                cv2.putText(overlay, f"DEFECT {max_score:.1f}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 255), thickness)

        heatmap_filename = "heatmap_" + os.path.basename(image_path)
        # Ensure static/results exists (handled by app.py ideally, but good safety)
        res_dir = os.path.join(os.path.dirname(image_path), "..", "static", "results")
        os.makedirs(res_dir, exist_ok=True)
        heatmap_path = os.path.join(res_dir, heatmap_filename)
        cv2.imwrite(heatmap_path, overlay)
        
        return {
            "score": float(max_score),
            "threshold": float(self.threshold),
            "is_anomaly": bool(is_anomaly),
            "heatmap_url": f"/static/results/{heatmap_filename}"
        }

    def save_model(self, path):
        if self.memory_bank is not None:
            data = {"memory_bank": self.memory_bank, "threshold": self.threshold}
            with open(path, 'wb') as f:
                pickle.dump(data, f)
            print(f"Model saved to {path}")

    def load_model(self, path):
        try:
            with open(path, 'rb') as f:
                data = pickle.load(f)
            
            if isinstance(data, dict):
                self.memory_bank = data.get("memory_bank")
                self.threshold = data.get("threshold", 5.0)
            elif isinstance(data, np.ndarray):
                self.memory_bank = data
                self.threshold = 5.0
            
            self.nn = NearestNeighbors(n_neighbors=3, algorithm='kd_tree', metric='euclidean', n_jobs=-1)
            self.nn.fit(self.memory_bank)
            print(f"Model loaded. threshold={self.threshold}")
        except Exception as e:
            print(f"Failed to load model: {e}")
            self.memory_bank = None
