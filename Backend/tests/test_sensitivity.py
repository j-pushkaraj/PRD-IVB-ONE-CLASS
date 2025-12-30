
# import unittest
# import torch
# import numpy as np
# import sys
# import os
# import shutil

# # Add src to path
# sys.path.append(os.path.join(os.getcwd(), 'src'))

# from ml.engine import OneClassModel

# class TestSensitivity(unittest.TestCase):
#     def setUp(self):
#         self.device = 'cpu'
#         if torch.backends.mps.is_available():
#             self.device = 'mps'
        
#         self.model = OneClassModel(device=self.device)
#         self.upload_dir = 'tests/data/train'
#         if os.path.exists(self.upload_dir):
#             shutil.rmtree(self.upload_dir)
#         os.makedirs(self.upload_dir)

#     def test_minute_anomaly(self):
#         print(f"Testing on device: {self.device}")
        
#         # 1. Create "Good" dataset (Random noise images with same seed pattern)
#         # We need realistic-ish images for ResNet to have non-zero features.
#         # Let's use random noise but consistent distribution.
        
#         train_loader = []
        
#         # Create 10 "good" images
#         for i in range(10):
#             # Base image: random noise
#             np.random.seed(42) 
#             img = np.random.normal(0.5, 0.1, (3, 224, 224)).astype(np.float32)
#             # Add some "texture" so it's not just pure noise
#             img[:, 50:150, 50:150] += 0.2
            
#             # Add slight variation per image to emulate real dataset
#             np.random.seed(i)
#             noise = np.random.normal(0, 0.01, (3, 224, 224)).astype(np.float32)
#             img += noise
            
#             # Normalize
#             img = (img - 0.45) / 0.225
#             train_loader.append(torch.from_numpy(img))
            
#         train_tensor = torch.stack(train_loader)
        
#         # 2. Train
#         # We need a DataLoader
#         from torch.utils.data import DataLoader
#         self.model.train(DataLoader(train_tensor, batch_size=5))
        
#         print(f"Max Training Score (Threshold Base): {self.model.max_score}")
        
#         # 3. Create "Minute Anomaly" image
#         # Same base as good image #0
#         np.random.seed(42)
#         bad_img = np.random.normal(0.5, 0.1, (3, 224, 224)).astype(np.float32)
#         bad_img[:, 50:150, 50:150] += 0.2
        
#         # Add a minute anomaly: A small 5x5 dot with different value
#         # 5x5 is minute in 224x224
#         bad_img[:, 100:105, 100:105] = 0.0 # Black dot
        
#         bad_img = (bad_img - 0.45) / 0.225
#         bad_tensor = torch.from_numpy(bad_img).unsqueeze(0).float()
        
#         # 4. Predict
#         score, _ = self.model.predict(bad_tensor)
        
#         # 5. Evaluate
#         # Current valid threshold logic in main.py is max_score * 1.2
#         threshold = self.model.max_score * 1.2
        
#         print(f"Anomaly Score: {score}")
#         print(f"Threshold: {threshold}")
        
#         if score > threshold:
#             print("SUCCESS: Minute anomaly detected!")
#         else:
#             print("FAILURE: Minute anomaly NOT detected.")
            
#         self.assertTrue(score > threshold, f"Score {score} should be > Threshold {threshold}")

# if __name__ == '__main__':
#     unittest.main()






import unittest
import numpy as np
import sys
import os
import shutil

# --------------------------------------------------
# Add src to path
# --------------------------------------------------
sys.path.append(os.path.join(os.getcwd(), 'src'))

from ml.engine import OneClassModel


class TestSensitivity(unittest.TestCase):

    def setUp(self):
        self.model = OneClassModel(device='cpu')

        self.upload_dir = 'tests/data/train'
        if os.path.exists(self.upload_dir):
            shutil.rmtree(self.upload_dir)
        os.makedirs(self.upload_dir)

    def test_minute_anomaly(self):
        print("Testing lightweight Pi anomaly detector")

        # --------------------------------------------------
        # 1. Create "Good" dataset (stable texture images)
        # --------------------------------------------------
        train_images = []

        for i in range(10):
            np.random.seed(42)
            img = np.random.normal(0.5, 0.05, (3, 224, 224)).astype(np.float32)

            # Add stable texture block
            img[:, 50:150, 50:150] += 0.15

            # Slight per-image variation
            np.random.seed(i)
            img += np.random.normal(0, 0.01, img.shape)

            train_images.append(img)

        # Convert to fake "dataloader"
        # engine.py expects iterable of batches shaped (N, C, H, W)
        train_tensor = np.stack(train_images)
        fake_loader = [train_tensor]

        # --------------------------------------------------
        # 2. Train
        # --------------------------------------------------
        self.model.train(fake_loader)

        print(f"Training threshold base: {self.model.max_score}")

        # --------------------------------------------------
        # 3. Create minute anomaly image
        # --------------------------------------------------
        np.random.seed(42)
        bad_img = np.random.normal(0.5, 0.05, (3, 224, 224)).astype(np.float32)
        bad_img[:, 50:150, 50:150] += 0.15

        # Minute anomaly: 5x5 black spot
        bad_img[:, 100:105, 100:105] = 0.0

        bad_tensor = np.expand_dims(bad_img, axis=0)

        # --------------------------------------------------
        # 4. Predict
        # --------------------------------------------------
        score, anomaly_map = self.model.predict(bad_tensor)

        # --------------------------------------------------
        # 5. Evaluate
        # --------------------------------------------------
        threshold = self.model.max_score * 1.2

        print(f"Anomaly score: {score}")
        print(f"Threshold: {threshold}")

        self.assertTrue(
            score > threshold,
            f"Minute anomaly NOT detected (score={score}, threshold={threshold})"
        )


if __name__ == '__main__':
    unittest.main()
