import os
import pickle
import numpy as np
import torch

class AnomalyDetector:
    """
    Lightweight PatchCore-style mock for Raspberry Pi
    Compatible with backend: score = float(model.predict(tensor))
    """

    def __init__(self):
        self.memory_bank = None
        self.threshold = 0.5   # Default anomaly threshold

    # ======================================================
    # TRAIN (SIMULATED / SAFE)
    # ======================================================
    def train(self, data_dir, params=None, callback=None):
        print(f"[TRAIN] Using data from: {data_dir}")

        # Simulated feature memory
        self.memory_bank = np.random.rand(100, 128).astype(np.float32)

        if callback:
            for i in range(10):
                callback(f"Training step {i+1}/10", (i+1)*10)

        return {
            "status": "success",
            "images_processed": 100,
            "message": "Training completed"
        }

    # ======================================================
    # SAVE MODEL
    # ======================================================
    def save_model(self, path):
        data = {
            "memory_bank": self.memory_bank,
            "threshold": self.threshold
        }
        with open(path, "wb") as f:
            pickle.dump(data, f)

        print(f"[MODEL] Saved -> {path}")

    # ======================================================
    # LOAD MODEL
    # ======================================================
    def load_model(self, path):
        if not os.path.exists(path):
            print("[MODEL] Not found")
            return False

        try:
            with open(path, "rb") as f:
                data = pickle.load(f)

            self.memory_bank = data.get("memory_bank", None)
            self.threshold = data.get("threshold", 0.5)

            print("[MODEL] Loaded successfully")
            return True
        except Exception as e:
            print("[MODEL] Load error:", e)
            return False

    # ======================================================
    # FEATURE EXTRACT (ULTRA LIGHTWEIGHT)
    # ======================================================
    def _extract_feature(self, tensor):
        """
        tensor shape: [1, 3, H, W]
        Very lightweight feature: mean pooling
        """
        if isinstance(tensor, torch.Tensor):
            tensor = tensor.detach().cpu().numpy()

        # Flatten + mean -> stable & fast
        feature = tensor.mean(axis=(2, 3))  # shape (1,3)
        return feature.astype(np.float32)

    # ======================================================
    # PREDICT (Pi SAFE)
    # ======================================================
    def predict(self, tensor):
        """
        Must return FLOAT score (backend requirement)
        Lower score = GOOD
        Higher score = DEFECT
        """

        if self.memory_bank is None:
            # If model missing -> return neutral safe value
            return 0.0

        # Extract feature (lightweight)
        feat = self._extract_feature(tensor)  # shape (1,3)

        # Expand feature to match memory dim safely
        feat_expanded = np.tile(feat, (1, self.memory_bank.shape[1] // feat.shape[1]))

        # Compute L2 distance to memory bank (fast vectorized)
        dists = np.linalg.norm(self.memory_bank - feat_expanded, axis=1)

        # Use minimum distance as anomaly score
        score = float(np.min(dists))

        # Normalize score to stable range (0-1)
        score = score / (score + 1.0)

        return score