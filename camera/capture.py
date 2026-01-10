from picamera2 import Picamera2
import cv2
import time
import os

picam = Picamera2()
picam.configure(picam.create_still_configuration())
picam.start()

def capture_image(output_dir):
    time.sleep(0.2)
    frame = picam.capture_array()
    
    # Create a unique filename
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"capture_{timestamp}.jpg"
    full_path = os.path.join(output_dir, filename)
    
    # Ensure directory exists (redundant if config does it, but safe)
    os.makedirs(output_dir, exist_ok=True)
    
    # Save the image
    cv2.imwrite(full_path, frame)
    return full_path
