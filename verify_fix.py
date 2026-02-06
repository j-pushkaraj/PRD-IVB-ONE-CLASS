import sys
import os

# Ensure we can import ml_engine from current directory
sys.path.append(os.getcwd())

try:
    print("Importing AnomalyDetector...")
    from ml_engine import AnomalyDetector
    print("Successfully imported.")
    
    print("Initializing AnomalyDetector (might take a moment to load ResNet)...")
    # We won't load a model file to keep it simple, just init the class
    ad = AnomalyDetector()
    print("Successfully initialized AnomalyDetector.")
    print("Verification passed.")
except Exception as e:
    print(f"Verification FAILED: {e}")
    sys.exit(1)
