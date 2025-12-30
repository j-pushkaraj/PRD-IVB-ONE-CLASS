from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import cv2
import numpy as np

app = Flask(__name__)
CORS(app)

BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, "data")
TRAIN_DIR = os.path.join(DATA_DIR, "train")
RESULTS_DIR = os.path.join(DATA_DIR, "results")
MODEL_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(TRAIN_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

MEAN_PATH = os.path.join(MODEL_DIR, "mean.npy")
STD_PATH = os.path.join(MODEL_DIR, "std.npy")

# --------------------------------------------------
# Utils
# --------------------------------------------------
def load_gray(path):
    img = cv2.imread(path)
    img = cv2.resize(img, (256, 256))
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)

# --------------------------------------------------
# Status
# --------------------------------------------------
@app.route("/status")
def status():
    return jsonify({
        "status": "ready",
        "trained": os.path.exists(MEAN_PATH)
    })

# --------------------------------------------------
# Upload Training Images
# --------------------------------------------------
@app.route("/upload_train", methods=["POST"])
def upload_train():
    for f in os.listdir(TRAIN_DIR):
        os.remove(os.path.join(TRAIN_DIR, f))

    files = request.files.getlist("files")
    for file in files:
        file.save(os.path.join(TRAIN_DIR, file.filename))

    return jsonify({"message": f"{len(files)} images uploaded"})

# --------------------------------------------------
# Train
# --------------------------------------------------
@app.route("/train", methods=["POST"])
def train():
    images = []

    for f in os.listdir(TRAIN_DIR):
        images.append(load_gray(os.path.join(TRAIN_DIR, f)))

    if len(images) < 2:
        return jsonify({"error": "Need at least 2 images"}), 400

    stack = np.stack(images)
    mean = np.mean(stack, axis=0)
    std = np.std(stack, axis=0) + 1e-6

    np.save(MEAN_PATH, mean)
    np.save(STD_PATH, std)

    threshold = 2.5

    return jsonify({
        "message": "Training complete",
        "threshold": threshold
    })

# --------------------------------------------------
# Predict
# --------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if not os.path.exists(MEAN_PATH):
        return jsonify({"error": "Model not trained"}), 400

    file = request.files["file"]

    input_path = os.path.join(RESULTS_DIR, "input.jpg")
    heatmap_path = os.path.join(RESULTS_DIR, "heatmap.jpg")
    result_path = os.path.join(RESULTS_DIR, "result.jpg")

    file.save(input_path)

    img = load_gray(input_path)
    mean = np.load(MEAN_PATH)
    std = np.load(STD_PATH)

    diff = np.abs(img - mean) / std
    score = float(np.mean(diff))
    threshold = 2.5

    # Heatmap
    heatmap = np.clip(diff * 255, 0, 255).astype(np.uint8)
    heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    cv2.imwrite(heatmap_path, heatmap)

    # Result overlay (simple)
    input_color = cv2.imread(input_path)
    heatmap_resized = cv2.resize(heatmap, (input_color.shape[1], input_color.shape[0]))
    result = cv2.addWeighted(input_color, 0.6, heatmap_resized, 0.4, 0)
    cv2.imwrite(result_path, result)

    status = "GOOD" if score < threshold else "DEFECT"

    return jsonify({
        "status": status,
        "score": score,
        "threshold": threshold,

        # ✅ FRONTEND-COMPATIBLE URLS
        "original_url": "/results/input.jpg",
        "depth_url": "/results/input.jpg",     # Pi-lite → reuse
        "heatmap_url": "/results/heatmap.jpg",
        "image_url": "/results/result.jpg"
    })

# --------------------------------------------------
# Serve Images
# --------------------------------------------------
@app.route("/results/<filename>")
def results(filename):
    return send_from_directory(RESULTS_DIR, filename)

# --------------------------------------------------
# Run
# --------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
