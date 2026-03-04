# 🏭 ONE-CLASS Anomaly Detection Pipeline (v2)

**A production-grade Visual Anomaly Detection System using WideResNet-101 and PaDiM-inspired statistical modeling.**

This system acts as a **Training & Distribution Server**. It receives "Good" images from remote units (like Raspberry Pi), trains a powerful defect detection model, and serves the trained model for edge deployment.

---

## ⚡ Quick Start

### 1. Training Server (Laptop/Desktop)
```bash
# Clone the repository
git clone <repo-url>
cd pipeline

# Setup and Run (Automated)
bash run.sh
```
*   **Access UI**: `http://localhost:5001`
*   **Note**: Requires Python 3.9+ (tested with 3.11.8).

### 2. Remote Inference Unit (e.g., Raspberry Pi)
For developing the remote unit, refer to the [Pi Unit Development Prompt](file:///Users/pushkarajjoshi/.gemini/antigravity/brain/554ba254-7321-490a-a23c-2ed9ea0ef38d/pi_unit_prompt.md).

---

## 🏛️ System Architecture

The pipeline uses a **De-coupled Architecture**:

1.  **TRAINING SERVER (This Hub)**
    *   **Role**: Heavy lifting. Handles data reception, training, and model distribution.
    *   **Key Features**:
        *   **API for Data**: Receives images via `POST /upload_images`.
        *   **API for Model**: Serves the trained `model.pkl` via `GET /download_model`.
        *   **Hyper-Augmentation**: Generates 50+ variations for every uploaded image.

2.  **REMOTE UNIT (Standalone)**
    *   **Role**: Edge capture and live inference.
    *   **Hardware**: Raspberry Pi + Camera.
    *   **Workflow**: Captures "Good" images -> Sends to Server -> Downloads Model -> Runs Local Inference.

---

## 🔌 API Documentation

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/upload_images` | `POST` | Upload images (individual or `dataset.zip`). |
| `/train` | `POST` | Trigger model training. |
| `/status` | `GET` | Check training progress. |
| `/download_model` | `GET` | Download the latest `model.pkl`. |

---

## 🛠️ Deployment Steps

1.  **Collect Data**: Send images from your remote unit to this server using `POST /upload_images`.
2.  **Train**: Use the Web UI or `POST /train` to build the anomaly detection model.
3.  **Deploy**: Once training is complete, your remote unit can download the model from `GET /download_model`.

---

**Powered by Advanced Computer Vision**
