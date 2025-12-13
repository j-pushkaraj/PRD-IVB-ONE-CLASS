from flask import Flask, request, jsonify, render_template, send_from_directory, url_for
from flask_cors import CORS
from gevent.pywsgi import WSGIServer
import os
import shutil
import numpy as np
import torch
import cv2
import time
import albumentations as A

# Silence Albumentations version check
os.environ["ALBUMENTATIONS_CHECK_VERSION"] = "0"

# ML Imports
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ml.engine import OneClassModel
from ml.preprocessing import Preprocessor
from ml.depth import DepthEstimator

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configuration
# Configuration
BASE_DIR = os.getcwd()
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'data/train')
RESULTS_FOLDER = os.path.join(BASE_DIR, 'data/results')
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'one_class_model.pkl')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)
os.makedirs('models', exist_ok=True)

class AppState:
    def __init__(self):
        self.device = 'cpu'
        if torch.backends.mps.is_available():
            self.device = 'mps'
        print(f"Using device: {self.device}")
        
        self.preprocessor = Preprocessor()
        self.depth_estimator = DepthEstimator(device=self.device)
        self.model = OneClassModel(device=self.device)
        
        if os.path.exists(MODEL_PATH):
            print("Loading existing model...")
            try:
                self.model.load(MODEL_PATH)
            except Exception as e:
                print(f"Failed to load model: {e}")

state = AppState()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status', methods=['GET'])
def status():
    return jsonify({"status": "ready", "model_loaded": state.model.cov_inv is not None})

@app.route('/upload_train', methods=['POST'])
def upload_train():
    # Clear existing data
    for f in os.listdir(UPLOAD_FOLDER):
        os.remove(os.path.join(UPLOAD_FOLDER, f))
        
    files = request.files.getlist('files')
    count = 0
    for file in files:
        if file.filename:
            file.save(os.path.join(UPLOAD_FOLDER, file.filename))
            count += 1
    return jsonify({"message": f"Uploaded {count} images"})

@app.route('/train', methods=['POST'])
def train():
    try:
        image_paths = [os.path.join(UPLOAD_FOLDER, f) for f in os.listdir(UPLOAD_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not image_paths:
            raise ValueError("No images found in data/train")

        # Augmentation Pipeline (10x Data Expansion)
        augmentor = A.Compose([
            A.Rotate(limit=15, p=0.7),
            A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.7),
            # GaussNoise var_limit (variance) -> std_range (std dev). Normalized 0-1.
            # 0.02 * 255 ~= 5.1, 0.05 * 255 ~= 12.75
            A.GaussNoise(std_range=(0.02, 0.05), p=0.5),
            # NO CROP as requested
        ])

        images = []
        for p in image_paths:
            try:
                img_bgr = state.preprocessor.process(p) # Loaded as RGB/BGR (H, W, C)
                
                # Generate 1 (Original) + 10 (Augmented) = 11 samples per image
                batch_imgs = [img_bgr]
                for _ in range(10):
                    aug = augmentor(image=img_bgr)["image"]
                    batch_imgs.append(aug)
                
                for img in batch_imgs:
                    img_t = img.transpose(2, 0, 1).astype(np.float32) / 255.0
                    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
                    std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
                    img_t = (img_t - mean) / std
                    images.append(torch.from_numpy(img_t))
            except Exception as e:
                print(f"Skipping {p}: {e}")
                
        if not images:
             raise ValueError("No valid images processed")
             
        # Batch tensor
        train_tensor = torch.stack(images) # (N, C, H, W)
        
        state.model.train(torch.utils.data.DataLoader(train_tensor, batch_size=8))
        state.model.save(MODEL_PATH)
        
        return jsonify({"message": "Training complete", "threshold": float(state.model.max_score)})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files['file']
        if not file:
            return jsonify({"error": "No file"}), 400
            
        # Save temp
        temp_path = os.path.join(RESULTS_FOLDER, "temp.jpg")
        file.save(temp_path)
        
        # Process
        img_orig = state.preprocessor.process(temp_path)
        img_t = img_orig.transpose(2, 0, 1).astype(np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)
        img_t = (img_t - mean) / std
        img_tensor = torch.from_numpy(img_t).unsqueeze(0) # (1, C, H, W)
        
        # 1. Depth Estimation
        depth_map = state.depth_estimator.estimate(img_orig)
        depth_norm = (depth_map - depth_map.min()) / (depth_map.max() - depth_map.min() + 1e-8)
        depth_vis = cv2.applyColorMap(np.uint8(depth_norm * 255), cv2.COLORMAP_MAGMA)
        depth_filename = f"depth_{file.filename}"
        cv2.imwrite(os.path.join(RESULTS_FOLDER, depth_filename), cv2.cvtColor(depth_vis, cv2.COLOR_RGB2BGR))
        
        # 2. Anomaly Detection
        score, anomaly_map = state.model.predict(img_tensor)
        
        # 3. Heatmap Generation
        anomaly_map_norm = (anomaly_map - anomaly_map.min()) / (anomaly_map.max() - anomaly_map.min() + 1e-8)
        heatmap = cv2.applyColorMap(np.uint8(anomaly_map_norm * 255), cv2.COLORMAP_JET)
        heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
        heatmap = cv2.resize(heatmap, (img_orig.shape[1], img_orig.shape[0]))
        
        heatmap_filename = f"heatmap_{file.filename}"
        cv2.imwrite(os.path.join(RESULTS_FOLDER, heatmap_filename), cv2.cvtColor(heatmap, cv2.COLOR_RGB2BGR))
        
        # 4. Overlay
        overlay = cv2.addWeighted(img_orig, 0.6, heatmap, 0.4, 0)
        
        # Dynamic Threshold (Fixed)
        threshold = state.model.max_score if state.model.max_score else 15.0
        # Add a safety margin (e.g., 20% tolerance)
        threshold = threshold * 1.2
        
        # 5. Defect Localization (Contours)
        # Resize anomaly map to original image size for contour finding
        anomaly_map_resized = cv2.resize(anomaly_map, (img_orig.shape[1], img_orig.shape[0]))
        
        # Create binary mask for defects
        defect_mask = (anomaly_map_resized > threshold).astype(np.uint8) * 255
        
        # Find contours
        contours, _ = cv2.findContours(defect_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Draw contours on the overlay
        # Draw Red Bounding Boxes for significant defects
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > 10: # Filter small noise
                x, y, w, h = cv2.boundingRect(cnt)
                cv2.rectangle(overlay, (x, y), (x+w, y+h), (255, 0, 0), 2) # Red Box (RGB)
                cv2.putText(overlay, "Defect", (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)

        res_filename = f"result_{file.filename}"
        res_path = os.path.join(RESULTS_FOLDER, res_filename)
        cv2.imwrite(res_path, cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))
        
        print(f"DEBUG: Image Score={score:.4f}, Threshold={threshold:.4f} (Base={state.model.max_score:.4f})")
    
        is_good = score < threshold
        status = "GOOD" if is_good else "DEFECT"
        
        return jsonify({
            "status": status,
            "score": float(score),
            "threshold": float(threshold),
            "image_url": f"/results/{res_filename}",
            "depth_url": f"/results/{depth_filename}",
            "heatmap_url": f"/results/{heatmap_filename}",
            "original_url": f"/results/temp.jpg"
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/results/<filename>')
def serve_result(filename):
    return send_from_directory(RESULTS_FOLDER, filename)

if __name__ == '__main__':
    # Use 0.0.0.0 to be accessible
    app.run(host='0.0.0.0', port=8000, debug=True)
