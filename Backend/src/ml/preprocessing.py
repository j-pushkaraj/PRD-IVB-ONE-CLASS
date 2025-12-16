import cv2
import numpy as np

class Preprocessor:
    def __init__(self, target_size=(224, 224), use_clahe=True):
        self.target_size = target_size
        self.use_clahe = use_clahe

        if self.use_clahe:
            self.clahe = cv2.createCLAHE(
                clipLimit=2.0,
                tileGridSize=(8, 8)
            )

    def process(self, image_path_or_array):
        """
        Input:
            - image path (str) OR
            - numpy array (H, W, 3)

        Output:
            - RGB image (H, W, 3), uint8
        """

        # -----------------------------
        # Load image
        # -----------------------------
        if isinstance(image_path_or_array, str):
            img = cv2.imread(image_path_or_array)
            if img is None:
                raise ValueError(f"Could not read image at {image_path_or_array}")
        else:
            img = image_path_or_array

        if img is None:
            raise ValueError("Empty image received in Preprocessor")

        # -----------------------------
        # Ensure 3-channel image
        # -----------------------------
        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)

        if img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        # OpenCV → RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # -----------------------------
        # Resize
        # -----------------------------
        img = cv2.resize(img, self.target_size, interpolation=cv2.INTER_AREA)

        # -----------------------------
        # CLAHE enhancement (optional)
        # -----------------------------
        if self.use_clahe:
            lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            l = self.clahe.apply(l)
            lab = cv2.merge((l, a, b))
            img = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

        # -----------------------------
        # Denoising (edge-preserving)
        # -----------------------------
        img = cv2.bilateralFilter(
            img,
            d=9,
            sigmaColor=75,
            sigmaSpace=75
        )

        # -----------------------------
        # Safety clamp
        # -----------------------------
        img = np.clip(img, 0, 255).astype(np.uint8)

        return img

    def preprocess_batch(self, image_paths):
        """
        Convenience batch processor
        """
        return [self.process(p) for p in image_paths]
