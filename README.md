# Raspberry Pi Inspection System

This project implements an automated visual inspection system running on a Raspberry Pi. It captures images using the Pi Camera, runs an anomaly detection model (One-Class Classifier), and displays the results.

## Requirements

-   Raspberry Pi (tested on Bookworm/Trixie OS)
-   Pi Camera (Module 3 or compatible)
-   Python 3.10+
-   Dependencies: `torch`, `torchvision`, `opencv-python`, `picamera2`, `flask`, `flask-cors`, `numpy`

## Setup

1.  **Clone/Navigate to the directory:**
    ```bash
    cd ~/Desktop/IVB/IVB
    ```

2.  **Create and activate virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    # Install PyTorch (CPU version for Pi is usually sufficient, or let pip resolve)
    pip install torch torchvision
    
    # Install OpenCV (GUI version required for display)
    pip install opencv-python
    
    # Install PiCamera2 (pre-installed on some Pi OS images, but good to verify)
    pip install picamera2
    
    # Install other requirements
    pip install -r requirements.txt
    ```

## Running the Application

### 1. Camera Inspection Loop

This is the main application that shows the live feed and inspection status.

**Option A: Simulation Mode (Recommended if `ml` module is missing)**
Uses the real camera but simulates the AI prediction logic.
```bash
export RUN_MODE=LAPTOP
./venv/bin/python -m app.camera_loop
```

**Option B: Production Mode**
Runs the full AI inference (requires `ml` module and trained model).
```bash
export RUN_MODE=PI
./venv/bin/python -m app.camera_loop
```
*Note: Press `Q` to exit the application window.*

### 2. Flask API Server (Optional)

Serves an API for external integration.
```bash
./venv/bin/python -m app.main
```

## Troubleshooting

-   **ModuleNotFoundError: No module named 'cv2'**:
    Ensure you are using the python executable inside the virtual environment (`./venv/bin/python`) or have activated it (`source venv/bin/activate`).
-   **libcamera-hello not found**:
    On newer Raspberry Pi OS versions, use `rpicam-hello` instead to test the camera.
-   **ModuleNotFoundError: No module named 'ml'**:
    Ensure the `ml` folder containing the model definition is present in the root directory. If missing, use `RUN_MODE=LAPTOP` to mock the predictions.
