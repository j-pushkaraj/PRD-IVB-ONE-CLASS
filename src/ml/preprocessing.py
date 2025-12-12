import cv2
import numpy as np

class Preprocessor:
    def __init__(self, target_size=(224, 224), use_clahe=True):
        self.target_size = target_size
        self.use_clahe = use_clahe
        if self.use_clahe:
            self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def process(self, image_path_or_array):
        """
        Reads an image (if path) or takes an array, resizes, and applies enhancement.
        Returns:
            np.ndarray: Processed image (H, W, 3) in RGB format.
        """
        if isinstance(image_path_or_array, str):
            img = cv2.imread(image_path_or_array)
            if img is None:
                raise ValueError(f"Could not read image at {image_path_or_array}")
        else:
            img = image_path_or_array

        # Convert to RGB if needed (OpenCV defaults to BGR)
        if len(img.shape) == 3 and img.shape[2] == 3:
             img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Resize
        img = cv2.resize(img, self.target_size)

        # Enhancement
        if self.use_clahe:
            # CLAHE is applied on L channel of LAB
            lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            l = self.clahe.apply(l)
            lab = cv2.merge((l, a, b))
            img = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

        # Denoising (FastNlMeans is good but slow, let's use GaussianBlur for speed/smoothness or bilateral)
        # Using bilateral filter to keep edges sharp
        img = cv2.bilateralFilter(img, 9, 75, 75)

        return img

    def preprocess_batch(self, image_paths):
        return [self.process(p) for p in image_paths]
