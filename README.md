# PRD-IVB: Industrial Vision-Based Product Inspection System

PRD-IVB is a distributed AI system designed for real-time industrial product inspection. It utilizes a **Raspberry Pi 5** for edge image acquisition and inference, and a **Laptop/Server** for heavy-duty model training using PatchCore-style anomaly detection.

## 🏗️ System Architecture

- **Pi Unit (Edge Device):**
  - **Backend (Python/Flask):** Handles camera control, local image storage, and real-time inference using a lightweight ML engine.
  - **Frontend (React):** Provides a premium dark-mode UI for monitoring, capturing datasets, and managing model synchronization.
- **Laptop Unit (Training Server):**
  - **Backend (Python/Flask):** Receives datasets from the Pi, performs high-performance training with augmentation, and serves the trained models.
  - **Dashboard (HTML/JS/Tailwind):** A dedicated console for monitoring training progress and tuning hyperparameters.

---

## 🚀 Getting Started

### 🖥️ Laptop Unit (Training Server)
Run these commands on your laptop to start the training backend and dashboard.

```bash
# 1. Access the laptop unit folder
cd laptop-unit

# 2. Setup Virtual Environment (Recommended)
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Run the Laptop Server
python app.py
```
*The Dashboard is now live at: `http://localhost:5001`*

---

### 🍓 Pi Unit (Acquisition & Inference)
Run these commands on your Raspberry Pi 5 (or Laptop during development).

#### 1. Start the Backend
```bash
# Access the backend folder
cd pi-unit/backend

# Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (Choose the file for your OS)
# For Raspberry Pi / Linux:
pip install -r ../requirements/pi.txt

# For Mac (if testing locally):
pip install -r ../requirements/mac.txt

# For Windows (if testing locally):
pip install -r ../requirements/win.txt

# Run the Pi Backend
python app.py
```
*Pi Backend is now running on port `5003`.*

#### 2. Start the React Frontend
```bash
# In a NEW terminal, access the frontend folder
cd pi-unit/frontend/react-ui

# Install Node.js packages
npm install

# Start the User Interface
npm run dev
```
*The UI is now accessible at the URL shown in your terminal (usually `http://localhost:5173`).*

---

## 🔄 The Complete Flow

```mermaid
graph TD
    A[Pi: Capture Good Images] --> B[Pi: Dataset Management]
    B --> C[Pi: Upload Zip to Laptop]
    C --> D[Laptop: Train Anomaly Model]
    D --> E[Laptop: Generate model.pkl]
    E --> F[Pi: Sync/Download Model]
    F --> G[Pi: Real-time Inspection]
    G --> H{Defect Found?}
    H -- Yes --> I[Red Highlight + High Score]
    H -- No --> J[Green Highlight + Low Score]
```

### Step-by-Step Guide:
1. **Acquisition:** Use the Pi's **Camera** page to capture images of "Normal/Good" products. Aim for at least 15-20 images for best results.
2. **Transfer:** Go to the **Dataset** page on the Pi, enter the Laptop's IP address, and click **Send Images**.
3. **Training:** On the Laptop's **Anomaly Detection Hub**, click **Start Training**. Monitor the progress bar until completion.
4. **Synchronization:** Once training is done, return to the Pi's **Dataset** page and click **Check & Sync**. This downloads the `model.pkl` to the Pi.
5. **Deployment:** Navigate to the **Inspection** (or Camera) page. The system will now use the trained model to highlight anomalies in real-time.

---

## 🛠️ Connection Details
- **Laptop Server:** Port `5001`
- **Pi Backend:** Port `5003`
- **Pi Frontend:** Port `5173` (Vite Default)
- **Shared Endpoint:** `/upload_images` (For dataset transfer)
- **Shared Endpoint:** `/download_model` (For model distribution)

---

## 🛡️ Security & Health
- Ensure both devices are on the same local network.
- Use the **System Status** card on the Pi Home page to verify backend and camera connectivity.
