import torch

class DepthEstimator:
    def __init__(self, device='cpu'):
        self.device = device
        self.model_type = "MiDaS_small"
        print(f"Loading {self.model_type}...")
        self.midas = torch.hub.load("intel-isl/MiDaS", self.model_type)
        self.midas.to(device)
        self.midas.eval()
        
        midas_transforms = torch.hub.load("intel-isl/MiDaS", "transforms")
        self.transform = midas_transforms.small_transform

    def estimate(self, img_rgb):
        # img_rgb: numpy (H, W, 3)
        input_batch = self.transform(img_rgb).to(self.device)
        
        with torch.no_grad():
            prediction = self.midas(input_batch)
            prediction = torch.nn.functional.interpolate(
                prediction.unsqueeze(1),
                size=img_rgb.shape[:2],
                mode="bicubic",
                align_corners=False,
            ).squeeze()
            
        return prediction.cpu().numpy()
