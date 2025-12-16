import torch
import cv2
import numpy as np

class DepthEstimator:
    def __init__(self, device="cpu"):
        self.device = device
        self.model_type = "MiDaS_small"

        print(f"[INFO] Loading depth model: {self.model_type}")

        # Load MiDaS model
        self.model = torch.hub.load(
            "intel-isl/MiDaS",
            self.model_type,
            trust_repo=True
        )

        self.model.to(self.device)
        self.model.eval()

        # Load transforms
        midas_transforms = torch.hub.load(
            "intel-isl/MiDaS",
            "transforms",
            trust_repo=True
        )

        self.transform = midas_transforms.small_transform

    def estimate(self, img_rgb):
        """
        Args:
            img_rgb (np.ndarray): RGB image (H, W, 3), uint8 or float

        Returns:
            np.ndarray: depth map (H, W) float32
        """

        if img_rgb is None:
            raise ValueError("DepthEstimator received empty image")

        # Ensure correct type
        if img_rgb.dtype != np.uint8:
            img_rgb = img_rgb.astype(np.uint8)

        # MiDaS expects RGB
        if img_rgb.shape[-1] != 3:
            raise ValueError("DepthEstimator expects RGB image")

        # Apply transform
        input_batch = self.transform(img_rgb).to(self.device)

        with torch.no_grad():
            prediction = self.model(input_batch)

            # Resize to original image size
            prediction = torch.nn.functional.interpolate(
                prediction.unsqueeze(1),
                size=img_rgb.shape[:2],
                mode="bicubic",
                align_corners=False
            ).squeeze(1)

        depth = prediction[0].cpu().numpy()

        # Safety cleanup
        depth = np.nan_to_num(depth, nan=0.0, posinf=0.0, neginf=0.0)

        return depth
