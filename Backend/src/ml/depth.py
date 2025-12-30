# import torch
# import cv2
# import numpy as np

# class DepthEstimator:
#     def __init__(self, device="cpu"):
#         self.device = device
#         self.model_type = "MiDaS_small"

#         print(f"[INFO] Loading depth model: {self.model_type}")

#         # Load MiDaS model
#         self.model = torch.hub.load(
#             "intel-isl/MiDaS",
#             self.model_type,
#             trust_repo=True
#         )

#         self.model.to(self.device)
#         self.model.eval()

#         # Load transforms
#         midas_transforms = torch.hub.load(
#             "intel-isl/MiDaS",
#             "transforms",
#             trust_repo=True
#         )

#         self.transform = midas_transforms.small_transform

#     def estimate(self, img_rgb):
#         """
#         Args:
#             img_rgb (np.ndarray): RGB image (H, W, 3), uint8 or float

#         Returns:
#             np.ndarray: depth map (H, W) float32
#         """

#         if img_rgb is None:
#             raise ValueError("DepthEstimator received empty image")

#         # Ensure correct type
#         if img_rgb.dtype != np.uint8:
#             img_rgb = img_rgb.astype(np.uint8)

#         # MiDaS expects RGB
#         if img_rgb.shape[-1] != 3:
#             raise ValueError("DepthEstimator expects RGB image")

#         # Apply transform
#         input_batch = self.transform(img_rgb).to(self.device)

#         with torch.no_grad():
#             prediction = self.model(input_batch)

#             # Resize to original image size
#             prediction = torch.nn.functional.interpolate(
#                 prediction.unsqueeze(1),
#                 size=img_rgb.shape[:2],
#                 mode="bicubic",
#                 align_corners=False
#             ).squeeze(1)

#         depth = prediction[0].cpu().numpy()

#         # Safety cleanup
#         depth = np.nan_to_num(depth, nan=0.0, posinf=0.0, neginf=0.0)

#         return depth






#raspberry pi compatible
# import numpy as np

# class DepthEstimator:
#     def __init__(self, device="cpu", enabled=False):
#         self.enabled = enabled
#         self.device = device
#         self.model = None
#         self.transform = None

#         if not self.enabled:
#             print("[INFO] Depth estimation DISABLED")
#             return

#         try:
#             import torch

#             print("[INFO] Loading MiDaS_small (Pi-safe)")
#             self.model = torch.hub.load(
#                 "intel-isl/MiDaS",
#                 "MiDaS_small",
#                 trust_repo=True
#             )

#             self.model.to(self.device)
#             self.model.eval()

#             transforms = torch.hub.load(
#                 "intel-isl/MiDaS",
#                 "transforms",
#                 trust_repo=True
#             )

#             self.transform = transforms.small_transform
#             print("[INFO] Depth model loaded")

#         except Exception as e:
#             print(f"[WARN] Depth disabled: {e}")
#             self.enabled = False

#     def estimate(self, img_rgb):
#         """
#         Returns depth map or zeros if disabled
#         """
#         if not self.enabled:
#             return np.zeros(img_rgb.shape[:2], dtype=np.float32)

#         import torch

#         input_batch = self.transform(img_rgb).to(self.device)

#         with torch.no_grad():
#             prediction = self.model(input_batch)

#             prediction = torch.nn.functional.interpolate(
#                 prediction.unsqueeze(1),
#                 size=img_rgb.shape[:2],
#                 mode="bicubic",
#                 align_corners=False
#             ).squeeze(1)

#         depth = prediction[0].cpu().numpy()
#         depth = np.nan_to_num(depth)
#         return depth











import cv2
import numpy as np

class DepthEstimator:
    """
    Raspberry Pi compatible pseudo-depth estimator
    Uses edge + gradient magnitude as depth proxy
    """

    def __init__(self, device="cpu"):
        print("[INFO] Using lightweight CV depth estimator (Pi compatible)")

    def estimate(self, img_rgb):
        """
        Args:
            img_rgb (np.ndarray): RGB image (H, W, 3)

        Returns:
            np.ndarray: pseudo depth map (H, W) float32
        """

        if img_rgb is None:
            raise ValueError("Empty image received")

        # Convert to grayscale
        gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

        # Sobel gradients
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)

        # Gradient magnitude
        depth = cv2.magnitude(gx, gy)

        # Normalize
        depth = cv2.normalize(depth, None, 0, 1, cv2.NORM_MINMAX)

        return depth.astype(np.float32)
