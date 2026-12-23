<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1e1b4b,50:6366f1,100:06b6d4&height=210&section=header&text=PRD-IVB%20One-Class&fontSize=42&fontColor=ffffff&fontAlignY=38&desc=PaDiM%20Anomaly%20Detection%20and%20MiDaS%20Depth%20Inspection%20Studio&descAlignY=60&descSize=16&animation=fadeIn" width="100%" alt="PRD-IVB-ONE-CLASS Banner" />
  <p>
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=16&duration=3000&pause=1000&color=818CF8&center=true&vCenter=true&width=760&height=34&lines=PaDiM+Multi-Scale+ResNet18+PCA+and+Mahalanobis+Anomaly+Maps;Intel+MiDaS+Monocular+Depth+Estimation+and+MAGMA+Overlays;OpenCV+Contour+Defect+Localization+on+Apple+Silicon+MPS" alt="Animated Highlights" />
  </p>


  <p>
    <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/PyTorch-ResNet18%20PaDiM-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white" alt="PyTorch" />
    <img src="https://img.shields.io/badge/MiDaS-Depth%20Estimation-7C3AED?style=for-the-badge&logo=intel&logoColor=white" alt="MiDaS" />
    <img src="https://img.shields.io/badge/OpenCV-CLAHE%20%2B%20Contours-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
    <img src="https://img.shields.io/badge/Flask-REST%20API-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
    <img src="https://img.shields.io/badge/Tailwind%20CSS-Alpine.js-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  </p>

  <p>
    <img src="https://img.shields.io/github/stars/j-pushkaraj/PRD-IVB-ONE-CLASS?style=for-the-badge&color=f59e0b&labelColor=0f172a" alt="Stars" />
    <img src="https://img.shields.io/github/forks/j-pushkaraj/PRD-IVB-ONE-CLASS?style=for-the-badge&color=06b6d4&labelColor=0f172a" alt="Forks" />
    <img src="https://img.shields.io/github/repo-size/j-pushkaraj/PRD-IVB-ONE-CLASS?style=for-the-badge&color=6366f1&labelColor=0f172a" alt="Repo Size" />
    <img src="https://img.shields.io/github/last-commit/j-pushkaraj/PRD-IVB-ONE-CLASS?style=for-the-badge&color=10b981&labelColor=0f172a" alt="Last Commit" />
  </p>

  <p>
    <a href="#-overview">Overview</a> •
    <a href="#-key-features">Features</a> •
    <a href="#-architecture">Architecture</a> •
    <a href="#-tech-stack">Tech Stack</a> •
    <a href="#-getting-started">Getting Started</a> •
    <a href="#-api-endpoints">API</a> •
    <a href="#-project-structure">Structure</a>
  </p>
</div>

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 🎯 Overview

**PRD-IVB-ONE-CLASS** is a one-class visual anomaly detection and spatial defect localization studio built for industrial quality inspection. Trained exclusively on defect-free (**GOOD**) reference images, it extracts multi-scale **ResNet18** patch embeddings (inspired by **PaDiM**), models normal appearance distributions via **StandardScaler + PCA + Mahalanobis covariance**, fuses **Intel MiDaS** monocular depth heatmaps, and draws red OpenCV bounding boxes around localized surface defects through a sleek dark **Flask + Tailwind CSS + Alpine.js** console.

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## ✨ Key Features

| Feature | Engineering Detail |
| :--- | :--- |
| 🧠 **PaDiM-Inspired Multi-Scale Engine** | Hooks `layer1` (56×56), `layer2` (28×28), and `layer3` (14×14) of pretrained **ResNet18** (448 concatenated channels) with `float64` PCA + covariance modeling. |
| 🔬 **Pixel-Level Defect Localization** | Computes spatial anomaly heatmaps (`COLORMAP_JET`), blends overlays with original frames, and isolates defects via `cv2.findContours` bounding boxes above `max_score * 1.2`. |
| 🌌 **Monocular Depth Estimation** | Integrates `intel-isl/MiDaS` (`MiDaS_small`) to generate `COLORMAP_MAGMA` depth visualizations alongside visual inspection results. |
| 🔄 **11× Albumentations Expansion** | Automatically expands every uploaded golden-run image with 10× non-cropping augmentations (`Rotate`, `RandomBrightnessContrast`, `GaussNoise`) for small-sample robustness. |
| 🎨 **CLAHE + Bilateral Preprocessing** | Enhances local contrast on the LAB luminance channel (`CLAHE`) while preserving sharp defect edges via bilateral denoising. |
| ⚡ **Hardware-Aware Execution** | Automatically utilizes Apple Silicon **MPS** acceleration when available, falling back smoothly to CPU with persistent `one_class_model.pkl` serialization. |

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 🏗️ Architecture

```mermaid
flowchart TD
    UI["Dark Web Studio - Tailwind CSS and Alpine.js"] -->|POST /upload_train| Upload["Golden-Run Image Store - data/train"]
    UI -->|POST /train| Pre["Preprocessor - Resize 224x224, CLAHE, Bilateral"]
    Upload --> Pre
    Pre -->|11x Expansion| Aug["Albumentations Pipeline - Rotate, Contrast, Noise"]
    Aug --> ResNet["ResNet18 Hooks - Layer1, Layer2, Layer3"]
    ResNet --> Stats["StandardScaler + PCA + Mahalanobis Covariance"]
    Stats --> Save[("Model Artifact - models/one_class_model.pkl")]

    UI -->|POST /predict| InferPre["Preprocessor - 224x224 RGB"]
    InferPre --> MiDaS["MiDaS_small Depth Estimator - MAGMA Map"]
    InferPre --> Engine["OneClassModel Predict - Spatial Anomaly Map"]
    Save -.-> Engine
    Engine --> Contours["OpenCV Contour Localization - Red Defect Boxes"]
    MiDaS --> Results["Flask JSON and Visual Overlays - /results/:filename"]
    Contours --> Results
    Results --> UI

    style UI fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#ffffff
    style ResNet fill:#312e81,stroke:#6366f1,stroke-width:2px,color:#ffffff
    style Stats fill:#1e3a8a,stroke:#38bdf8,stroke-width:2px,color:#ffffff
    style MiDaS fill:#4c1d95,stroke:#a78bfa,stroke-width:2px,color:#ffffff
    style Contours fill:#7f1d1d,stroke:#f87171,stroke-width:2px,color:#ffffff
    style Results fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ffffff
```

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 🛠️ Tech Stack

| Layer | Technology | Role in Project |
| :--- | :--- | :--- |
| **Deep Learning** | ![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white) ![Torchvision](https://img.shields.io/badge/ResNet18-F97316?style=flat-square&logo=pytorch&logoColor=white) | Multi-scale intermediate feature extraction & Apple MPS/CPU inference |
| **Depth Vision** | ![MiDaS](https://img.shields.io/badge/Intel_MiDaS-0071C5?style=flat-square&logo=intel&logoColor=white) | Monocular depth map estimation (`MiDaS_small`) |
| **Image Processing** | ![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white) ![Albumentations](https://img.shields.io/badge/Albumentations-0EA5E9?style=flat-square&logo=python&logoColor=white) | CLAHE contrast normalization, bilateral filtering, 10× augmentation & contour overlays |
| **Statistics** | ![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white) ![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=flat-square&logo=scipy&logoColor=white) | `StandardScaler`, PCA dimensionality reduction & Mahalanobis distance scoring |
| **Backend & UI** | ![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white) ![Tailwind](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white) ![Alpine.js](https://img.shields.io/badge/Alpine.js-8BC0D0?style=flat-square&logo=alpinedotjs&logoColor=black) | REST API (`port 8000`) & interactive dark inspection dashboard |

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 🚀 Getting Started

### Prerequisites
- Python **3.10+**
- `pip` and `venv`

### 1. Clone & Create Virtual Environment
```bash
git clone https://github.com/j-pushkaraj/PRD-IVB-ONE-CLASS.git
cd PRD-IVB-ONE-CLASS
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Inspection Studio
```bash
# Recommended helper script
./run.sh

# Or direct execution
python src/app/main.py
```
Open **`http://localhost:8000`** in your browser to upload good reference images, train the one-class model, and inspect test images with live heatmaps, depth maps, and defect bounding boxes.

### 4. Run Unit & Integration Tests
```bash
python -m unittest discover -s tests
```

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 📡 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the Tailwind CSS + Alpine.js Anomaly Check Studio |
| `GET` | `/status` | Returns server readiness and whether a trained covariance model is loaded |
| `POST` | `/upload_train` | Clears previous training set and uploads new `GOOD` reference images (`files`) |
| `POST` | `/train` | Runs CLAHE preprocessing, 11× Albumentations expansion, PaDiM training & persists `models/one_class_model.pkl` |
| `POST` | `/predict` | Evaluates a test `file`, returning `GOOD`/`DEFECT`, anomaly score, threshold, overlay, heatmap & depth URLs |
| `GET` | `/results/<filename>` | Serves generated inspection overlays, heatmaps, and depth maps |

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

## 📁 Project Structure

```text
PRD-IVB-ONE-CLASS/
├── run.sh                         # Virtualenv-safe launch script
├── requirements.txt               # PyTorch, OpenCV, Albumentations, Flask, ONNX deps
├── src/
│   ├── app/
│   │   ├── main.py                # Flask REST server (port 8000) & contour overlay pipeline
│   │   └── templates/
│   │       └── index.html         # Dark Tailwind CSS + Alpine.js inspection UI
│   └── ml/
│       ├── engine.py              # OneClassModel (ResNet18 hooks + PCA + Mahalanobis)
│       ├── depth.py               # MiDaS_small monocular depth estimator
│       ├── preprocessing.py       # Resize, LAB CLAHE & bilateral filter preprocessor
│       └── utils.py               # Directory helper utilities
└── tests/
    ├── test_app_integration.py    # End-to-end /predict defect bounding box verification
    └── test_sensitivity.py        # Minute 5x5 anomaly sensitivity unit test
```

<div align="center">
  <img src="https://raw.githubusercontent.com/j-pushkaraj/j-pushkaraj/main/assets/divider.svg?v=3" width="100%" alt="" />
</div>

<div align="center">
  <h3>👨‍💻 Author</h3>
  <p>Crafted with precision by <b>Pushkaraj Joshi</b></p>
  <a href="https://github.com/j-pushkaraj">
    <img src="https://img.shields.io/badge/GitHub-@j--pushkaraj-6366F1?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Profile" />
  </a>
  <p><i>⭐ Star this repository if you found it useful!</i></p>
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1e1b4b,50:6366f1,100:06b6d4&height=110&section=footer" width="100%" alt="Footer" />
</div>
