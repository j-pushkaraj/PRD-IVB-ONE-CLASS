import os

def ensure_dir(path: str):
    """
    Create directory if it does not exist.
    Safe to call multiple times.
    """
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def is_image_file(filename: str) -> bool:
    """
    Check if file extension is a supported image.
    """
    return filename.lower().endswith((
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".tiff",
        ".tif"
    ))


def normalize_image(img):
    """
    Normalize image to float32 [0,1].
    Useful for debugging or visualization.
    """
    return img.astype("float32") / 255.0


def denormalize_image(img):
    """
    Convert normalized image back to uint8.
    """
    img = img * 255.0
    return img.clip(0, 255).astype("uint8")
