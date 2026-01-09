from flask import Flask, jsonify
from flask_cors import CORS
import torch, cv2, os
import numpy as np

from app.config import *
from app.utils import normalize
from ml.engine import OneClassModel

app = Flask(__name__)
CORS(app)

model = OneClassModel(device="cpu")
model.load(MODEL_PATH)

@app.route("/predict", methods=["GET"])
def predict():
    files = os.listdir(INPUT_DIR)
    if not files:
        return jsonify({"status": "NO_IMAGE"})

    img_path = os.path.join(INPUT_DIR, files[0])
    img = cv2.imread(img_path)

    x = normalize(img)
    x = torch.from_numpy(x).unsqueeze(0).float()

    score, _ = model.predict(x)
    threshold = model.max_score * THRESHOLD_MULTIPLIER

    decision = "OK" if score < threshold else "NOT_OK"

    os.remove(img_path)

    return jsonify({
        "decision": decision,
        "score": round(float(score), 2),
        "threshold": round(float(threshold), 2)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
