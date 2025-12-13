import torch
import torch.nn.functional as F
from torchvision.models import resnet18, ResNet18_Weights
import numpy as np
from scipy.spatial.distance import mahalanobis
from scipy.ndimage import gaussian_filter
from tqdm import tqdm
import pickle
import os
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import joblib

class OneClassModel:
    def __init__(self, device='cpu', backbone='resnet18'):
        self.device = device
        # Load Pretrained ResNet
        self.model = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1)
        self.model.to(device)
        self.model.eval()
        
        # We need to hook into the intermediate layers
        self.outputs = []
        def hook(module, input, output):
            self.outputs.append(output)

        # Register hooks for layer1, layer2, layer3
        self.model.layer1[-1].register_forward_hook(hook)
        self.model.layer2[-1].register_forward_hook(hook)
        self.model.layer3[-1].register_forward_hook(hook)
        
        self.mean = None
        self.cov_inv = None
        self.max_score = None
        self.pca = None  # Feature Reducer
        self.scaler = None # Feature Scaler for stability
        self.embedding_vectors = []

    def _extract_features(self, images):
        """
        images: Batch of tensors (B, C, H, W) normalized
        """
        self.outputs = []
        with torch.no_grad():
            _ = self.model(images.to(self.device))
        
        # self.outputs contains [layer1_out, layer2_out, layer3_out]
        # We need to embedding them.
        # Resize all to the largest spatial resolution (layer1) to concat
        # Layer 1: usually 56x56
        # Layer 2: 28x28
        # Layer 3: 14x14
        
        embedding_vectors = self.outputs[0]
        for i in range(1, len(self.outputs)):
            embedding_vectors = torch.cat([
                embedding_vectors, 
                F.interpolate(self.outputs[i], size=embedding_vectors.shape[-2:], mode='bilinear', align_corners=False)
            ], dim=1)
            
        return embedding_vectors

    def train(self, data_loader):
        """
        data_loader: Yields batches of images
        """
        print("Starting training (feature extraction)...")
        all_embeddings = []
        
        for batch in tqdm(data_loader):
            # batch should be normalized tensor
            embeddings = self._extract_features(batch)
            # embeddings shape: (B, C, H, W)
            all_embeddings.append(embeddings.cpu().numpy())
            
        all_embeddings = np.concatenate(all_embeddings, axis=0)
        # Shape: (N, C, H, W)
        N, C, H, W = all_embeddings.shape
        
        # Randomly select a subset of channels if C is too large (PaDiM optimization)
        # For ResNet18: L1(64) + L2(128) + L3(256) = 448 channels.
        # We can keep all or reduce to 100 via PCA or random selection.
        # For accuracy, let's keep all for now or do random selection if slow.
        # We'll stick to full features for "World Class" accuracy unless OOM.
        
        N, C, H, W = all_embeddings.shape
        
        print(f"Calculating stats for {N} images with {C} features at {H}x{W} resolution...")
        
        # Stability: Convert to float64 for all statistical computations (PCA, Covariance)
        # ResNet outputs float32, but sklearn/scipy need float64 to avoid overflow/underflow
        all_embeddings = all_embeddings.astype(np.float64)
        
        # PCA Dimensionality Reduction
        # We want to reduce C (448) to something < N (e.g. 40)
        # Flatten to (N*H*W, C) for training PCA
        flat_embeddings = all_embeddings.transpose(0, 2, 3, 1).reshape(-1, C)
        
        # Sanitize: Replace NaNs/Infs and CLIP large values
        flat_embeddings = np.nan_to_num(flat_embeddings, nan=0.0, posinf=0.0, neginf=0.0)
        flat_embeddings = np.clip(flat_embeddings, -1e6, 1e6) 
        
        # Standard Scaling (Crucial for PCA stability)
        print("Normalizing features...")
        self.scaler = StandardScaler()
        flat_embeddings_scaled = self.scaler.fit_transform(flat_embeddings)
        flat_embeddings_scaled = np.nan_to_num(flat_embeddings_scaled, nan=0.0, posinf=0.0, neginf=0.0)
        flat_embeddings_scaled = np.clip(flat_embeddings_scaled, -1e6, 1e6)
        
        # Target ~40 components to be safe with N=66 (aug)
        n_components = min(40, N - 2) 
        if n_components < 1: n_components = 1
            
        # Subsample for PCA training to avoid memory/overflow issues with large N
        # 50,000 samples is plenty to estimate covariance of 448 features
        max_pca_samples = 50000
        if flat_embeddings_scaled.shape[0] > max_pca_samples:
            indices = np.random.choice(flat_embeddings_scaled.shape[0], max_pca_samples, replace=False)
            flat_embeddings_pca = flat_embeddings_scaled[indices]
        else:
            flat_embeddings_pca = flat_embeddings_scaled

        print(f"Fitting PCA to reduce dims from {C} to {n_components} (using {flat_embeddings_pca.shape[0]} samples)...")
        self.pca = PCA(n_components=n_components)
        self.pca.fit(flat_embeddings_pca)
        
        # Transform all data (we need all data transformed for the final distribution map)
        flat_embeddings_reduced = self.pca.transform(flat_embeddings_scaled)
        C = n_components # Update C to new dimension
        
        # Reshape back to (N, H, W, C) -> (H*W, N, C) for PaDiM
        reshaped_embeddings = flat_embeddings_reduced.reshape(N, H, W, C).transpose(1, 2, 0, 3).reshape(H*W, N, C)
        
        self.mean = np.mean(reshaped_embeddings, axis=1) # (H*W, C)
        
        # Now C is small (~40), so N (66) > C.
        # We can safely calculate Full Covariance (Mahalanobis)
        print("Calculating Full Covariance Matrix...")
        self.cov_inv = []
        identity = np.identity(C) * 0.01
        for i in range(H * W):
             cov = np.cov(reshaped_embeddings[i], rowvar=False) + identity
             self.cov_inv.append(np.linalg.inv(cov))
        
        self.cov_inv = np.array(self.cov_inv) # (H*W, C, C)
        self.training_hw = (H, W)
        
        # Dynamic Thresholding: Calculate max score on training data
        print("Calculating dynamic threshold...")
        max_scores = []
        train_samples = reshaped_embeddings.transpose(1, 0, 2) # (N, H*W, C)
        
        for n in range(N):
            dist_list = []
            for i in range(H*W):
                mean = self.mean[i]
                cov_inv = self.cov_inv[i]
                sample = train_samples[n, i]
                delta = sample - mean
                m_dist = np.sqrt(np.dot(np.dot(delta, cov_inv), delta))
                dist_list.append(m_dist)
            
            # CONSISTENCY: Apply same smoothing as predict
            dist_map = np.array(dist_list).reshape(H, W)
            dist_map = gaussian_filter(dist_map, sigma=1.1)
            max_scores.append(np.max(dist_map))
            
        self.max_score = np.max(max_scores)
        print(f"Training complete. Max training score (threshold base): {self.max_score}")

    def predict(self, image_tensor):
        """
        image_tensor: (1, C, H, W) normalized
        Returns: anomaly_score, anomaly_map
        """
        embeddings = self._extract_features(image_tensor)
        # Shape: (1, C, H, W)
        embeddings = embeddings.cpu().numpy()
        _, C, H, W = embeddings.shape
        
        # PCA Transform (Ensure float64)
        flat_embedding = embeddings.transpose(0, 2, 3, 1).reshape(-1, C).astype(np.float64)
        flat_embedding = np.nan_to_num(flat_embedding, nan=0.0, posinf=0.0, neginf=0.0)
        flat_embedding = np.clip(flat_embedding, -1e6, 1e6)
        
        if self.pca is not None and self.scaler is not None:
             flat_embedding_scaled = self.scaler.transform(flat_embedding)
             flat_embedding_scaled = np.nan_to_num(flat_embedding_scaled, nan=0.0, posinf=0.0, neginf=0.0)
             flat_embedding_scaled = np.clip(flat_embedding_scaled, -1e6, 1e6)
             flat_embedding_reduced = self.pca.transform(flat_embedding_scaled)
             reshaped_embedding = flat_embedding_reduced # (H*W, new_C)
        else:
             reshaped_embedding = flat_embedding # Legacy / No PCA
             
        # Mahalanobis distance
        dist_list = []
        for i in range(H*W):
            mean = self.mean[i]
            cov_inv = self.cov_inv[i]
            sample = reshaped_embedding[i]
            
            # fast mahalanobis: sqrt((x-u)^T * S^-1 * (x-u))
            delta = sample - mean
            m_dist = np.sqrt(np.dot(np.dot(delta, cov_inv), delta))
            dist_list.append(m_dist)
            
        dist_map = np.array(dist_list).reshape(H, W)
        
        # Upsample to original image size (e.g., 224x224)
        # We can use scipy zoom or cv2 resize
        dist_map = gaussian_filter(dist_map, sigma=1.1) # Smooth it (Sigma 1.1)
        
        score = np.max(dist_map)
        return score, dist_map

    def save(self, path):
        with open(path, 'wb') as f:
            pickle.dump({
                'mean': self.mean, 
                'cov_inv': self.cov_inv, 
                'hw': self.training_hw, 
                'max_score': self.max_score,
                'pca': self.pca,
                'scaler': self.scaler
            }, f)
            
    def load(self, path):
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.mean = data['mean']
            self.cov_inv = data['cov_inv']
            self.training_hw = data['hw']
            self.max_score = data.get('max_score', 15.0) 
            self.pca = data.get('pca', None)
            self.scaler = data.get('scaler', None)
