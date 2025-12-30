# from flask import Flask, request, jsonify, send_from_directory
# from flask_cors import CORS
# import os
# import sys
# import numpy as np
# import torch
# import cv2
# import albumentations as A
# from torch.utils.data import DataLoader

# # Silence Albumentations version check
# os.environ["ALBUMENTATIONS_CHECK_VERSION"] = "0"

# # --------------------------------------------------
# # App setup
# # --------------------------------------------------
# app = Flask(__name__)
# CORS(app)

# # --------------------------------------------------
# # Paths & config
# # --------------------------------------------------
# BASE_DIR = os.getcwd()

# DATA_DIR = os.path.join(BASE_DIR, "data")
# TRAIN_DIR = os.path.join(DATA_DIR, "train")
# RESULTS_DIR = os.path.join(DATA_DIR, "results")
# MODELS_DIR = os.path.join(BASE_DIR, "models")

# MODEL_PATH = os.path.join(MODELS_DIR, "one_class_model.pkl")

# os.makedirs(TRAIN_DIR, exist_ok=True)
# os.makedirs(RESULTS_DIR, exist_ok=True)
# os.makedirs(MODELS_DIR, exist_ok=True)

# # --------------------------------------------------
# # ML imports
# # --------------------------------------------------
# sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
# # from ml.engine import OneClassModel   #COMMENTED BECAUSE NO USE
# from ml.preprocessing import Preprocessor
# from ml.depth import DepthEstimator

# # --------------------------------------------------
# # App state (loaded once)
# # --------------------------------------------------
# class AppState:
#     def __init__(self):
#         self.device = "cpu"
#         if torch.backends.mps.is_available():
#             self.device = "mps"

#         print(f"[INFO] Using device: {self.device}")

#         self.preprocessor = Preprocessor()
#         self.depth_estimator = DepthEstimator(device=self.device)
#         self.model = OneClassModel(device=self.device)

#         if os.path.exists(MODEL_PATH):
#             try:
#                 print("[INFO] Loading existing model...")
#                 self.model.load(MODEL_PATH)
#             except Exception as e:
#                 print(f"[WARN] Failed to load model: {e}")

# state = AppState()

# # --------------------------------------------------
# # Health check
# # --------------------------------------------------
# @app.route("/status", methods=["GET"])
# def status():
#     return jsonify({
#         "status": "ready",
#         "model_loaded": state.model.cov_inv is not None
#     })

# # --------------------------------------------------
# # Upload training images
# # --------------------------------------------------
# @app.route("/upload_train", methods=["POST"])
# def upload_train():
#     try:
#         # Clear old training images
#         for f in os.listdir(TRAIN_DIR):
#             os.remove(os.path.join(TRAIN_DIR, f))

#         files = request.files.getlist("files")
#         if not files:
#             return jsonify({"error": "No files received"}), 400

#         count = 0
#         for file in files:
#             if file and file.filename:
#                 save_path = os.path.join(TRAIN_DIR, file.filename)
#                 file.save(save_path)
#                 count += 1

#         return jsonify({"message": f"Uploaded {count} images"})
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# # --------------------------------------------------
# # Train model
# # --------------------------------------------------
# @app.route("/train", methods=["POST"])
# def train():
#     try:
#         image_paths = [
#             os.path.join(TRAIN_DIR, f)
#             for f in os.listdir(TRAIN_DIR)
#             if f.lower().endswith((".png", ".jpg", ".jpeg"))
#         ]

#         if len(image_paths) < 2:
#             return jsonify({"error": "At least 2 training images required"}), 400

#         augmentor = A.Compose([
#             A.Rotate(limit=15, p=0.7),
#             A.RandomBrightnessContrast(0.2, 0.2, p=0.7),
#             A.GaussNoise(std_range=(0.02, 0.05), p=0.5)
#         ])

#         tensors = []

#         for path in image_paths:
#             img = state.preprocessor.process(path)

#             # original + augmented
#             samples = [img]
#             for _ in range(5):
#                 samples.append(augmentor(image=img)["image"])

#             for im in samples:
#                 im = im.astype(np.float32) / 255.0
#                 im = im.transpose(2, 0, 1)

#                 mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
#                 std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)

#                 im = (im - mean) / std
#                 tensors.append(torch.from_numpy(im))

#         train_tensor = torch.stack(tensors)

#         loader = DataLoader(
#             train_tensor,
#             batch_size=8,
#             shuffle=False,
#             drop_last=False
#         )

#         state.model.train(loader)
#         state.model.save(MODEL_PATH)

#         return jsonify({
#             "message": "Training complete",
#             "threshold": float(state.model.max_score)
#         })

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 500

# # --------------------------------------------------
# # Predict (inference)
# # --------------------------------------------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     try:
#         file = request.files.get("file")
#         if not file:
#             return jsonify({"error": "No file uploaded"}), 400

#         temp_path = os.path.join(RESULTS_DIR, "temp.jpg")
#         file.save(temp_path)

#         img_orig = state.preprocessor.process(temp_path)

#         img_t = img_orig.astype(np.float32) / 255.0
#         img_t = img_t.transpose(2, 0, 1)

#         mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(3, 1, 1)
#         std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(3, 1, 1)

#         img_t = (img_t - mean) / std
#         img_tensor = torch.from_numpy(img_t).unsqueeze(0)

#         # Depth estimation
#         depth = state.depth_estimator.estimate(img_orig)
#         depth_norm = (depth - depth.min()) / (depth.max() - depth.min() + 1e-8)
#         depth_img = cv2.applyColorMap(
#             (depth_norm * 255).astype(np.uint8),
#             cv2.COLORMAP_MAGMA
#         )
#         depth_file = "depth.jpg"
#         cv2.imwrite(os.path.join(RESULTS_DIR, depth_file), depth_img)

#         # Anomaly detection
#         score, anomaly_map = state.model.predict(img_tensor)

#         anomaly_norm = (anomaly_map - anomaly_map.min()) / (anomaly_map.max() - anomaly_map.min() + 1e-8)
#         heatmap = cv2.applyColorMap(
#             (anomaly_norm * 255).astype(np.uint8),
#             cv2.COLORMAP_JET
#         )
#         heatmap = cv2.resize(heatmap, (img_orig.shape[1], img_orig.shape[0]))

#         heatmap_file = "heatmap.jpg"
#         cv2.imwrite(os.path.join(RESULTS_DIR, heatmap_file), heatmap)

#         overlay = cv2.addWeighted(img_orig, 0.6, heatmap, 0.4, 0)

#         threshold = (state.model.max_score or 15.0) * 1.2
#         status = "GOOD" if score < threshold else "DEFECT"

#         result_file = "result.jpg"
#         cv2.imwrite(os.path.join(RESULTS_DIR, result_file), overlay)

#         return jsonify({
#             "status": status,
#             "score": float(score),
#             "threshold": float(threshold),
#             "original_url": "/results/temp.jpg",
#             "depth_url": f"/results/{depth_file}",
#             "heatmap_url": f"/results/{heatmap_file}",
#             "image_url": f"/results/{result_file}"
#         })

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return jsonify({"error": str(e)}), 500

# # --------------------------------------------------
# # Serve result images
# # --------------------------------------------------
# @app.route("/results/<filename>")
# def serve_results(filename):
#     return send_from_directory(RESULTS_DIR, filename)

# # --------------------------------------------------
# # Run
# # --------------------------------------------------
# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=8000, debug=True)






# # Raspberry Pi compatible LITE backend with Depth toggle
# # from flask import Flask, request, jsonify, send_from_directory
# # from flask_cors import CORS
# # import os
# # import cv2
# # import numpy as np
# # import torch
# # import sys
# # import os

# # CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# # SRC_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))

# # if SRC_DIR not in sys.path:
# #     sys.path.insert(0, SRC_DIR)

# # from ml.engine import OneClassModel
# # from ml.preprocessing import Preprocessor
# # from ml.depth import DepthEstimator

# # # ----------------------------
# # # Raspberry Pi safety
# # # ----------------------------
# # torch.set_num_threads(2)

# # # ----------------------------
# # # App setup
# # # ----------------------------
# # app = Flask(__name__, template_folder="templates")
# # CORS(app)

# # BASE_DIR = os.getcwd()
# # DATA_DIR = os.path.join(BASE_DIR, "data")
# # TRAIN_DIR = os.path.join(DATA_DIR, "train")
# # RESULTS_DIR = os.path.join(DATA_DIR, "results")
# # MODELS_DIR = os.path.join(BASE_DIR, "models")

# # os.makedirs(TRAIN_DIR, exist_ok=True)
# # os.makedirs(RESULTS_DIR, exist_ok=True)
# # os.makedirs(MODELS_DIR, exist_ok=True)

# # MODEL_PATH = os.path.join(MODELS_DIR, "one_class_model.pkl")

# # # ----------------------------
# # # Depth toggle (DEFAULT OFF)
# # # ----------------------------
# # ENABLE_DEPTH = False

# # # ----------------------------
# # # App state
# # # ----------------------------
# # pre = Preprocessor()
# # model = OneClassModel()
# # depth = DepthEstimator(device="cpu", enabled=ENABLE_DEPTH)

# # if os.path.exists(MODEL_PATH):
# #     model.load(MODEL_PATH)

# # # ----------------------------
# # # Routes
# # # ----------------------------
# # @app.route("/status")
# # def status():
# #     return jsonify({
# #         "status": "ready",
# #         "model_loaded": model.mean is not None,
# #         "depth_enabled": ENABLE_DEPTH
# #     })


# # # ----------------------------
# # # Toggle depth ON / OFF
# # # ----------------------------
# # @app.route("/config/depth", methods=["POST"])
# # def toggle_depth():
# #     global ENABLE_DEPTH, depth

# #     data = request.get_json(force=True)
# #     ENABLE_DEPTH = bool(data.get("enabled", False))

# #     depth = DepthEstimator(device="cpu", enabled=ENABLE_DEPTH)

# #     print(f"[INFO] Depth enabled: {ENABLE_DEPTH}")

# #     return jsonify({
# #         "depth_enabled": ENABLE_DEPTH
# #     })


# # # ----------------------------
# # # Upload training images
# # # ----------------------------
# # @app.route("/upload_train", methods=["POST"])
# # def upload_train():
# #     for f in os.listdir(TRAIN_DIR):
# #         os.remove(os.path.join(TRAIN_DIR, f))

# #     files = request.files.getlist("files")
# #     for f in files:
# #         f.save(os.path.join(TRAIN_DIR, f.filename))

# #     return jsonify({"uploaded": len(files)})


# # # ----------------------------
# # # Train model
# # # ----------------------------
# # @app.route("/train", methods=["POST"])
# # def train():
# #     imgs = []

# #     for f in os.listdir(TRAIN_DIR):
# #         img = pre.process(os.path.join(TRAIN_DIR, f))
# #         img = img.astype(np.float32) / 255.0
# #         img = img.transpose(2, 0, 1)
# #         imgs.append(torch.from_numpy(img))

# #     if len(imgs) < 2:
# #         return jsonify({"error": "Need at least 2 images"}), 400

# #     loader = torch.utils.data.DataLoader(
# #         torch.stack(imgs),
# #         batch_size=2,
# #         shuffle=False
# #     )

# #     model.train(loader)
# #     model.save(MODEL_PATH)

# #     return jsonify({"threshold": float(model.max_score)})


# # # ----------------------------
# # # Predict
# # # ----------------------------
# # @app.route("/predict", methods=["POST"])
# # def predict():
# #     file = request.files.get("file")
# #     if not file:
# #         return jsonify({"error": "No file uploaded"}), 400

# #     # ---------- Paths ----------
# #     input_path = os.path.join(RESULTS_DIR, "original.jpg")
# #     heatmap_path = os.path.join(RESULTS_DIR, "heatmap.jpg")
# #     depth_path = os.path.join(RESULTS_DIR, "depth.jpg")
# #     result_path = os.path.join(RESULTS_DIR, "result.jpg")

# #     file.save(input_path)

# #     # ---------- Original ----------
# #     img = pre.process(input_path)

# #     img_t = torch.from_numpy(
# #         img.astype(np.float32) / 255.0
# #     ).permute(2, 0, 1).unsqueeze(0)

# #     # ---------- PaDiM ----------
# #     score, amap = model.predict(img_t)

# #     amap_norm = (amap - amap.min()) / (amap.max() + 1e-8)

# #     heat = cv2.applyColorMap(
# #         (amap_norm * 255).astype(np.uint8),
# #         cv2.COLORMAP_JET
# #     )
# #     heat = cv2.resize(heat, (img.shape[1], img.shape[0]))
# #     cv2.imwrite(heatmap_path, heat)

# #     # ---------- Depth (SAFE FALLBACK) ----------
# #     depth_map = depth.estimate(img)
# #     depth_norm = (depth_map - depth_map.min()) / (depth_map.max() + 1e-8)
# #     depth_img = cv2.applyColorMap(
# #         (depth_norm * 255).astype(np.uint8),
# #         cv2.COLORMAP_MAGMA
# #     )
# #     cv2.imwrite(depth_path, depth_img)

# #     # ---------- Final Overlay ----------
# #     result = cv2.addWeighted(img, 0.6, heat, 0.4, 0)
# #     cv2.imwrite(result_path, result)

# #     # ---------- Response ----------
# #     return jsonify({
# #         "status": "GOOD" if score < model.max_score * 1.2 else "DEFECT",
# #         "score": float(score),

# #         "original_url": "/results/original.jpg",
# #         "depth_url": "/results/depth.jpg",
# #         "heatmap_url": "/results/heatmap.jpg",
# #         "image_url": "/results/result.jpg"
# #     })


# # # ----------------------------
# # # Serve result images
# # # ----------------------------
# # @app.route("/results/<name>")
# # def results(name):
# #     return send_from_directory(RESULTS_DIR, name)


# # # ----------------------------
# # # Run
# # # ----------------------------
# # if __name__ == "__main__":
# #     app.run(host="0.0.0.0", port=8000)


from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import cv2
import numpy as np

# --------------------------------------------------
# App setup
# --------------------------------------------------
app = Flask(__name__)
CORS(app)

# --------------------------------------------------
# Paths
# --------------------------------------------------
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
    if img is None:
        raise ValueError(f"Failed to read image: {path}")
    img = cv2.resize(img, (256, 256))
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)

# --------------------------------------------------
# Status
# --------------------------------------------------
@app.route("/status", methods=["GET"])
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
    # Clear previous images
    for f in os.listdir(TRAIN_DIR):
        os.remove(os.path.join(TRAIN_DIR, f))

    files = request.files.getlist("files")

    if not files:
        return jsonify({"error": "No files received"}), 400

    for file in files:
        file.save(os.path.join(TRAIN_DIR, file.filename))

    return jsonify({
        "message": f"{len(files)} training images uploaded"
    })

# --------------------------------------------------
# Train
# --------------------------------------------------
@app.route("/train", methods=["POST"])
def train():
    images = []

    for f in os.listdir(TRAIN_DIR):
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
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
        "message": "Training completed successfully",
        "threshold": threshold
    })

# --------------------------------------------------
# Predict
# --------------------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if not os.path.exists(MEAN_PATH):
        return jsonify({"error": "Model not trained"}), 400

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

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

    # Overlay result
    original = cv2.imread(input_path)
    heatmap_resized = cv2.resize(
        heatmap,
        (original.shape[1], original.shape[0])
    )
    overlay = cv2.addWeighted(original, 0.6, heatmap_resized, 0.4, 0)
    cv2.imwrite(result_path, overlay)

    status = "GOOD" if score < threshold else "DEFECT"

    return jsonify({
        "status": status,
        "score": score,
        "threshold": threshold,

        # Frontend-compatible URLs
        "original_url": "/results/input.jpg",
        "depth_url": "/results/input.jpg",
        "heatmap_url": "/results/heatmap.jpg",
        "image_url": "/results/result.jpg"
    })

# --------------------------------------------------
# Serve Result Images
# --------------------------------------------------
@app.route("/results/<filename>")
def results(filename):
    return send_from_directory(RESULTS_DIR, filename)

# --------------------------------------------------
# Run
# --------------------------------------------------
if __name__ == "__main__":
    print("[INFO] Backend running on http://localhost:8000")
    app.run(host="0.0.0.0", port=8000, debug=True)
