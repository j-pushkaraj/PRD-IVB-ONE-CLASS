# app/utils.py
import torch
import cv2
import numpy as np
import os
from app.config import MODEL_PATH, THRESHOLD

RUN_MODE = os.getenv("RUN_MODE", "PI")

if RUN_MODE == "PI":
    from ml.engine import OneClassModel
    from ml.preprocessing import Preprocessor

    device = "cpu"
    model = OneClassModel(device=device)
    model.load(MODEL_PATH)
    preprocessor = Preprocessor()


def predict_image(image_path):
    if RUN_MODE == "LAPTOP":
        # simulation mode
        import random
        score = random.uniform(10, 30)
        status = "OK" if score < THRESHOLD else "NOT_OK"
        return {
            "status": status,
            "score": score,
            "label": "dent" if status == "NOT_OK" else None
        }

    img = preprocessor.process(image_path)
    img = img.astype(np.float32) / 255.0
    img = img.transpose(2, 0, 1)

    mean = np.array([0.485, 0.456, 0.406]).reshape(3,1,1)
    std = np.array([0.229, 0.224, 0.225]).reshape(3,1,1)
    img = (img - mean) / std

    tensor = torch.from_numpy(img).unsqueeze(0)

    score, _ = model.predict(tensor)
    status = "OK" if score < THRESHOLD else "NOT_OK"

    return {
        "status": status,
        "score": score,
        "label": "dent" if status == "NOT_OK" else None
    }
