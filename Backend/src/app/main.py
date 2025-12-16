from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import numpy as np
import torch
import cv2
import albumentations as A
from torch.utils.data import DataLoader

# Silence Albumentations version check
os.environ["ALBUMENTATIONS_CHECK_VERSION"] = "0"

# --------------------------------------------------
# App setup
# --------------------------------------------------
app = Flask(__name__)
CORS(app)

# --------------------------------------------------
# Paths & config
# --------------------------------------------------
BASE_DIR = os.getcwd()

DATA_DIR = os.path.join(BASE_DIR, "data")
TRAIN_DIR = os.path.join(DATA_DIR, "train")
RESULTS_DIR = os.path.join(DATA_DIR, "results")
MODELS_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(MODELS_DIR, "one_class_model.pkl")

os.makedirs(TRAIN_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# --------------------------------------------------
# ML imports
# --------------------------------------------------
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from ml.engine import OneClassModel
from ml.preprocessing import Preprocessor
from ml.depth import DepthEstimator

# --------------------------------------------------
# App state (loaded once)
# --------------------------------------------------
class AppState:
    def __init__(self):
        self.device = "cpu"
        if torch.backends.mps.is_available():
            self.device = "mps"

        print(f"[INFO] Using device: {self.device}")

        self.preprocessor = Preprocessor()
        self.depth_estimator = DepthEstimator(device=self.device)
        self.model = OneClassModel(device=self.device)

        if os.path.exists(MODEL_PATH):
            try:
                print("[INFO] Loading existing model...")
                self.model.load(MODEL_PATH)
            except Exception as e:
                print(f"[WARN] Failed to load model: {e}")

state = AppState()

# --------------------------------------------------
# Health check
# --------------------------------------------------
@app.route("/status", methods=["GET"])
def status():
    return jsonify({
        "status": "ready",
        "model_loaded": state.model.cov_inv is not None
    })

# --------------------------------------------------
# Upload training images
# --------------------------------------------------
@app.route("/upload_train", methods=["POST"])
def upload_train():
    try:
        # Clear old training images
        for f in os.listdir(TRAIN_DIR):
            os.remove(os.path.join(TRAIN_DIR, f))

        files = request.files.getlist("files")
        if not files:
            return jsonify({"error": "No files received"}), 400

        count = 0
        for file in files:
            if file and file.filename:
                save_path = os.path.join(TRAIN_DIR, file.filename)
                file.save(save_path)
                count += 1

        return jsonify({"message": f"Uploaded {count} images"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# Train model
# --------------------------------------------------
@app.route("/train", methods=["POST"])
def train():
    try:
        image_paths = [
            os.path.join(TRAIN_DIR, f)
            for f in os.listdir(TRAIN_DIR)
            if f.lower().endswith((".png", ".jpg", ".jpeg"))
        ]

        if len(image_paths) < 2:
            return jsonify({"error": "At least 2 training images required"}), 400

        augmentor = A.Compose([
            A.Rotate(limit=15, p=0.7),
            A.RandomBrightnessContrast(0.2, 0.2, p=0.7),
            A.GaussNoise(std_range=(0.02, 0.05), p=0.5)
        ])

        tensors = []

        for path in image_paths:
            img = state.preprocessor.process(path)

            # original + augmented
            samples = [img]
            for _ in range(5):
                samples.append(augmentor(image=img)["image"])

            for im in samples:
                im = im.astype(np.float32) / 255.0
                im = im.transpose(2, 0, 1)

                mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
                std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)

                im = (im - mean) / std
                tensors.append(torch.from_numpy(im))

        train_tensor = torch.stack(tensors)

        loader = DataLoader(
            train_tensor,
            batch_size=8,
            shuffle=False,
            drop_last=False
        )

        state.model.train(loader)
        state.model.save(MODEL_PATH)

        return jsonify({
            "message": "Training complete",
            "threshold": float(state.model.max_score)
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# Predict (inference)
# --------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files.get("file")
        if not file:
            return jsonify({"error": "No file uploaded"}), 400

        temp_path = os.path.join(RESULTS_DIR, "temp.jpg")
        file.save(temp_path)

        img_orig = state.preprocessor.process(temp_path)

        img_t = img_orig.astype(np.float32) / 255.0
        img_t = img_t.transpose(2, 0, 1)

        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)

        img_t = (img_t - mean) / std
        img_tensor = torch.from_numpy(img_t).unsqueeze(0)

        # Depth estimation
        depth = state.depth_estimator.estimate(img_orig)
        depth_norm = (depth - depth.min()) / (depth.max() - depth.min() + 1e-8)
        depth_img = cv2.applyColorMap(
            (depth_norm * 255).astype(np.uint8),
            cv2.COLORMAP_MAGMA
        )
        depth_file = "depth.jpg"
        cv2.imwrite(os.path.join(RESULTS_DIR, depth_file), depth_img)

        # Anomaly detection
        score, anomaly_map = state.model.predict(img_tensor)

        anomaly_norm = (anomaly_map - anomaly_map.min()) / (anomaly_map.max() - anomaly_map.min() + 1e-8)
        heatmap = cv2.applyColorMap(
            (anomaly_norm * 255).astype(np.uint8),
            cv2.COLORMAP_JET
        )
        heatmap = cv2.resize(heatmap, (img_orig.shape[1], img_orig.shape[0]))

        heatmap_file = "heatmap.jpg"
        cv2.imwrite(os.path.join(RESULTS_DIR, heatmap_file), heatmap)

        overlay = cv2.addWeighted(img_orig, 0.6, heatmap, 0.4, 0)

        threshold = (state.model.max_score or 15.0) * 1.2
        status = "GOOD" if score < threshold else "DEFECT"

        result_file = "result.jpg"
        cv2.imwrite(os.path.join(RESULTS_DIR, result_file), overlay)

        return jsonify({
            "status": status,
            "score": float(score),
            "threshold": float(threshold),
            "original_url": "/results/temp.jpg",
            "depth_url": f"/results/{depth_file}",
            "heatmap_url": f"/results/{heatmap_file}",
            "image_url": f"/results/{result_file}"
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# Serve result images
# --------------------------------------------------
@app.route("/results/<filename>")
def serve_results(filename):
    return send_from_directory(RESULTS_DIR, filename)

# --------------------------------------------------
# Run
# --------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
