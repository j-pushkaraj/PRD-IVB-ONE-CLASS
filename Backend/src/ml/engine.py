import torch
import torch.nn.functional as F
import numpy as np
import pickle
from torchvision.models import resnet18, ResNet18_Weights
from scipy.ndimage import gaussian_filter
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from tqdm import tqdm

class OneClassModel:
    def __init__(self, device="cpu"):
        self.device = device

        # ---------------- Backbone ----------------
        self.backbone = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1)
        self.backbone.to(self.device)
        self.backbone.eval()

        # Hook outputs
        self._features = []
        def hook(_, __, output):
            self._features.append(output)

        self.backbone.layer1[-1].register_forward_hook(hook)
        self.backbone.layer2[-1].register_forward_hook(hook)
        self.backbone.layer3[-1].register_forward_hook(hook)

        # ---------------- Model params ----------------
        self.mean = None
        self.cov_inv = None
        self.max_score = None
        self.training_hw = None
        self.pca = None
        self.scaler = None

    # ------------------------------------------------
    # Feature extraction
    # ------------------------------------------------
    def _extract_features(self, x):
        self._features = []
        with torch.no_grad():
            _ = self.backbone(x.to(self.device))

        base = self._features[0]
        for feat in self._features[1:]:
            feat = F.interpolate(
                feat,
                size=base.shape[-2:],
                mode="bilinear",
                align_corners=False
            )
            base = torch.cat([base, feat], dim=1)

        return base

    # ------------------------------------------------
    # Train
    # ------------------------------------------------
    def train(self, dataloader):
        print("[INFO] Extracting features...")
        embeddings = []

        for batch in tqdm(dataloader):
            feats = self._extract_features(batch)
            embeddings.append(feats.cpu().numpy())

        embeddings = np.concatenate(embeddings, axis=0)  # (N, C, H, W)
        N, C, H, W = embeddings.shape
        self.training_hw = (H, W)

        print(f"[INFO] Feature map: {N} samples | {C} channels | {H}x{W}")

        # ---- reshape ----
        emb = embeddings.transpose(0, 2, 3, 1).reshape(-1, C)
        emb = emb.astype(np.float64)
        emb = np.nan_to_num(emb)

        # ---- scale ----
        self.scaler = StandardScaler()
        emb = self.scaler.fit_transform(emb)

        # ---- PCA ----
        pca_dim = min(40, C, emb.shape[0] - 1)
        self.pca = PCA(n_components=pca_dim)
        emb = self.pca.fit_transform(emb)

        # ---- reshape for PaDiM ----
        emb = emb.reshape(N, H, W, pca_dim)
        emb = emb.transpose(1, 2, 0, 3).reshape(H * W, N, pca_dim)

        print("[INFO] Computing mean & covariance...")
        self.mean = np.mean(emb, axis=1)
        self.cov_inv = []

        eps = np.eye(pca_dim) * 0.01
        for i in range(H * W):
            cov = np.cov(emb[i], rowvar=False) + eps
            self.cov_inv.append(np.linalg.inv(cov))

        self.cov_inv = np.array(self.cov_inv)

        # ---- threshold ----
        print("[INFO] Computing dynamic threshold...")
        scores = []

        for n in range(N):
            dist = []
            for i in range(H * W):
                d = emb[i, n] - self.mean[i]
                dist.append(np.sqrt(d @ self.cov_inv[i] @ d))

            dist = np.array(dist).reshape(H, W)
            dist = gaussian_filter(dist, sigma=1.1)
            scores.append(dist.max())

        self.max_score = float(np.max(scores))
        print(f"[INFO] Training complete | threshold = {self.max_score:.4f}")

    # ------------------------------------------------
    # Predict
    # ------------------------------------------------
    def predict(self, image_tensor):
        feats = self._extract_features(image_tensor)
        feats = feats.cpu().numpy()

        _, C, H, W = feats.shape
        feats = feats.transpose(0, 2, 3, 1).reshape(-1, C)
        feats = feats.astype(np.float64)
        feats = np.nan_to_num(feats)

        feats = self.scaler.transform(feats)
        feats = self.pca.transform(feats)

        dist = []
        for i in range(H * W):
            d = feats[i] - self.mean[i]
            dist.append(np.sqrt(d @ self.cov_inv[i] @ d))

        dist = np.array(dist).reshape(H, W)
        dist = gaussian_filter(dist, sigma=1.1)

        score = float(dist.max())
        return score, dist

    # ------------------------------------------------
    # Save / Load
    # ------------------------------------------------
    def save(self, path):
        with open(path, "wb") as f:
            pickle.dump({
                "mean": self.mean,
                "cov_inv": self.cov_inv,
                "training_hw": self.training_hw,
                "max_score": self.max_score,
                "pca": self.pca,
                "scaler": self.scaler
            }, f)

    def load(self, path):
        with open(path, "rb") as f:
            data = pickle.load(f)

        self.mean = data["mean"]
        self.cov_inv = data["cov_inv"]
        self.training_hw = data["training_hw"]
        self.max_score = data["max_score"]
        self.pca = data["pca"]
        self.scaler = data["scaler"]
