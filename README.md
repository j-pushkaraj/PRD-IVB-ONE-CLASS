# 🏭 ONE-CLASS Anomaly Detection Pipeline (v2)

**A production-grade Visual Anomaly Detection System using WideResNet-101 and PaDiM-inspired statistical modeling.**

This system allows you to train a powerful defect detection model using **only "Good" images** (Zero-Defect Training). It is designed to run on a **Laptop (Training Server)** and deploy to a **Raspberry Pi (Inference Unit)** for edge detection.

---

## ⚡ Quick Start

### 1. Training Server (Laptop)
```bash
# Clone the repository
git clone <repo-url>
cd pipeline

# Setup and Run (Automated)
bash run.sh
```
*   **Access UI**: `http://localhost:5001`
*   **Note**: Requires Python 3.9+ (tested with 3.11.8).

### 2. Inference Unit (Raspberry Pi)
```bash
# Clone and Install
git clone <repo-url>
cd pipeline
pip install -r requirements.txt

# Run
python pi_app.py
```
*   **Access UI**: `http://<PI_IP_ADDRESS>:5003`

---

## 🏛️ System Architecture

The pipeline consists of two main components:

1.  **TRAINING SERVER (Mac/Linux/Windows Users)**
    *   **Role**: Heavy lifting. Handles data collection, model training, and augmentation.
    *   **Hardware**: Laptop or Desktop with decent CPU/GPU.
    *   **Software**: Python Flask, PyTorch, WideResNet-101.
    *   **Key Features**:
        *   **Hyper-Augmentation**: Generates 50+ variations for every uploaded image to simulate real-world conditions (lighting, blur, rotation).
        *   **Memory Bank**: Stores feature embeddings of "Good" parts.
        *   **Auto-Calibration**: Automatically calculates the optimal anomaly threshold.

2.  **INFERENCE UNIT (Raspberry Pi 5)**
    *   **Role**: Edge deployment. Captures images and runs live detection.
    *   **Hardware**: Raspberry Pi 4 or 5 + USB Camera.
    *   **Software**: Python Flask, OpenCV.
    *   **Key Features**:
        *   **Live Feed**: Streams video from the camera.
        *   **Image Capture**: Captures high-res images and sends them to the Training Server.
        *   **Model Sync**: Receives the trained model from the Server for offline inference.

---

## 📖 Usage Workflow

### Step 1: Data Collection (Pi -> Laptop)
1.  Open the **Pi UI** (`http://<PI_IP>:5003`).
2.  Place a **GOOD** part under the camera.
3.  Click **"Capture"** to take photos of different angles/lighting.
4.  Captured images are saved on the Pi.
5.  Enter your **Laptop's IP Address** in the "Transfer to Server" box and click **"Transfer"**.
    *   The images will disappear from the Pi and appear in the Laptop's `uploads/` folder.

### Step 2: Training (Laptop)
1.  Open the **Laptop UI** (`http://localhost:5001`).
2.  Use the **"Train Model"** section.
3.  The system will:
    *   Read the transferred images.
    *   Generate 10-50 variations per image (Augmentation).
    *   Build the statistical model.
    *   Save `models/model.pkl`.

### Step 3: Deployment (Laptop -> Pi)
1.  In the **Laptop UI**, look for the **"Deploy to Pi"** section.
2.  Enter the **Pi's IP Address**.
3.  Click **"Deploy"**.
    *   The 250MB+ model file handles chunked transfer to the Pi.
    *   The Pi automatically restarts its inference engine with the new model.

### Step 4: Live Inference (Pi)
1.  On the **Pi UI**, click **"Start Inference"** (or use the API).
2.  The Pi now compares new camera images against the model.
3.  **Result**:
    *   **Normal**: Green indicator.
    *   **Defect**: Red box drawn around the exact location of the defect + Anomaly Score.

---

## 📂 Project Structure

```
pipeline/
├── app.py              # [Laptop] Main Training Server & UI
├── pi_app.py           # [Pi] Camera, Transfer, & Inference Server
├── ml_engine.py        # [Shared] Core AI Logic (PatchCore algorithm)
├── run.sh              # [Laptop] Auto-start script
├── requirements.txt    # Python dependencies
├── templates/          # Graphical Interface (HTML)
├── static/             # CSS, JS, and Images
├── models/             # Where trained models are stored
└── uploads/            # Temporary storage for training images
```

## 🛠️ Troubleshooting

*   **Connection Refused?** Ensure both devices are on the same Wi-Fi network.
*   **Model Transfer Fails?** The model file is large (~300MB). Ensure a stable connection. The system uses chunked transfer to handle this.
*   **"No Module Named..."?** Make sure you activated the virtual environment (`source venv/bin/activate`) before running python.
*   **Port in Use?** If port 5001 is busy, run `lsof -i :5001` and kill the process.

---
**Powered by Advanced Computer Vision**
