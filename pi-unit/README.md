# PRD-IVB-ONE-CLASS: Industrial Vision System

This project is a standalone vision-based product inspection system designed for Raspberry Pi. It integrates with a remote "One-Class Anomaly Detection" training server.

## System Overview

The application is designed for distributed operation:
- **Raspberry Pi**: Captures images, manages datasets, and performs real-time defect detection.
- **Laptop/Server**: Receives datasets, trains anomaly detection models, and serves them back to the Pi.

## Key Features

- **Live Stream**: Real-time camera feed with defect/normal status overlays.
- **Automated Capture**: Continuous image acquisition for training dataset creation.
- **Model Sync**: One-click model synchronization from the remote training server.
- **Stand-alone Inference**: Local ML execution using `ml_engine.py` (no cloud required for inspection).
- **Internet Ready**: Secure and robust data transfer optimized for remote connections.

## Setup Instructions

### 1. Requirements
Ensure you have Python 3.9+ and the following system dependencies (for Raspberry Pi):
```bash
sudo apt update
sudo apt install libcamera-dev python3-pip -y
```

### 2. Virtual Environment (Recommended)
It is highly recommended to use a virtual environment to isolate project dependencies.

**Mac / Linux / Raspberry Pi**:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**:
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Installation
Once the virtual environment is activated, install the dependencies for your platform:

For **Raspberry Pi**:
```bash
pip install -r requirements/pi.txt
```

For **Mac Development**:
```bash
pip install -r requirements/mac.txt
```

For **Windows Development**:
```bash
pip install -r requirements/win.txt
```

## Cross-Platform Development
The application includes a **Mock Camera** mode. If `picamera2` is not detected (e.g., on Mac or Windows), it will automatically fall back to using your system's default webcam via OpenCV. This allows you to test the UI and ML logic without actual Pi hardware.

#### Start the Pi Unit Backend:
```bash
cd backend
python app.py
```
Default URL: `http://localhost:5003`

#### Start the Laptop Training Server:
```bash
cd backend
python laptop_server.py
```
Default URL: `http://localhost:5001`

#### Start the React Frontend:
```bash
cd frontend/react-ui
npm install
npm run dev
```

## API Endpoints (Pi Unit)

- `GET /video_feed`: Live stream with ML overlay.
- `POST /capture`: Manual image acquisition.
- `POST /sync_model`: Pull latest `model.pkl` from the server.
- `POST /upload_to_laptop`: Transfer dataset to the training server.

## IP Connection Guide

For the system to work across different devices (Pi and Laptop), you need to know their IP addresses:

### 1. Find Your IPs
- **On Mac/Linux**: Run `ifconfig` or `hostname -I` (Typical: `192.168.0.101`)
- **On Windows**: Run `ipconfig` (Typical: `192.168.1.5`)

### 2. Configuration Scenarios
- **Same Network (Local)**: Use the internal IP (e.g., `192.168.0.x`).
- **Across Internet**: Use a **Public Static IP** or a VPN/SD-WAN like **Tailscale** or **ZeroTier**. Enter this IP in the UI when prompted for the "Laptop IP".

### 3. Ports
- **Pi Backend**: `5003`
- **Laptop Server**: `5001`
- **React UI**: `5173` (default Vite port)

---

## AI Integration

The system uses a **One-Class Anomaly Detection** approach (PatchCore-style). The `AnomalyDetector` class in `ml_engine.py` handles image preprocessing and local distance-based score calculation.
