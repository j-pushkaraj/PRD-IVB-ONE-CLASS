# app/config.py
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "output")
MODEL_PATH = os.path.join(BASE_DIR, "models", "one_class_model.pkl")

THRESHOLD = 15.88

os.makedirs(OUTPUT_DIR, exist_ok=True)
