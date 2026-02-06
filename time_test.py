import cv2
import numpy as np
import os
import shutil
import time
from ml_engine import AnomalyDetector

DATA_DIR = "timing_test_data"
NUM_IMAGES = 66

def generate_data():
    if os.path.exists(DATA_DIR):
        shutil.rmtree(DATA_DIR)
    os.makedirs(DATA_DIR)
    
    # Generate 66 empty images
    for i in range(NUM_IMAGES):
        img = np.zeros((320, 320, 3), dtype=np.uint8)
        cv2.imwrite(os.path.join(DATA_DIR, f"image_{i}.png"), img)

def run_test():
    generate_data()
    print(f"Testing training time on {NUM_IMAGES} images...")
    
    start_time = time.time()
    detector = AnomalyDetector()
    detector.train(DATA_DIR, {}, callback=lambda msg, p: print(f"{p}% - {msg}"))
    end_time = time.time()
    
    print(f"\nTotal Time: {end_time - start_time:.2f} seconds")
    
    # Cleanup
    if os.path.exists(DATA_DIR):
        shutil.rmtree(DATA_DIR)

if __name__ == "__main__":
    run_test()
