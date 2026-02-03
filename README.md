# Enterprise Anomaly Detection Pipeline

**A One-Class Classification System for visual defect detection.**

This project uses advanced Computer Vision and Machine Learning to detect defects in manufactured parts. It learns what a "Good" part looks like and flags anything that deviates from that norm.

---

## 🚀 Key Features

*   **Few-Shot Learning**: Can learn from just **10-12 images** of good parts.
*   **Hyper-Augmentation (50x)**: It "dreams" up 50 variations for every image you upload (rotates, blurs, zooms) to understand real-world conditions.
*   **Zero-Defect Training**: You only need to train it on GOOD parts. You don't need to find defective parts to train it.
*   **Visual Feedback**: Draws a red box and arrow pointing exactly to where the defect is.

---

## 🛠️ Installation & Setup

You don't need to manually install Python libraries. We have an auto-setup script.

1.  **Open Terminal** in this folder.
2.  **Run the script**:
    ```bash
    bash run.sh
    ```
    *This will automatically create a virtual environment, install dependencies, and start the server.*

3.  **Open Browser**: Go to `http://localhost:5001`

---

## 📖 How It Works (For Non-Experts)

1.  **The "Brain" (Backbone)**:
    We use a pre-trained AI called **WideResNet-101**. It has already looked at millions of random images (cats, dogs, cars), so it knows how to see shapes, edges, and textures. We don't re-train this brain; we just use it to "look" at your parts.

2.  **Memory Bank**:
    When you upload images of your "Good" parts, the AI breaks them down into thousands of tiny puzzle pieces (features). It stores all these pieces in a giant "Memory Bank".

3.  **Hyper-Augmentation**:
    To make the model robust, when you upload **1 image**, the AI automatically generates **50 variations** of it (tilted, darker, lighter, blurry). This teaches the AI that a "Good" part is still good even if the lighting changes or the camera shakes slightly.

4.  **Detection (The Test)**:
    When you show it a new image, it breaks it down into puzzle pieces again. For every piece, it asks: *"Do I have this piece in my Memory Bank?"*
    *   **Yes**: It's normal.
    *   **No**: It's an anomaly (Defect).
    It then creates a "Heatmap" showing where the unfamiliar pieces are.

---

## 📸 Usage Guide

### 1. Training (Teaching the AI)
1.  Click **"Upload Training Images"**.
2.  Select **10 to 12** high-quality images of **GOOD** parts (no defects).
3.  Wait for the "Processing" bar. It might feel slow because it is doing **50x augmentation** behind the scenes.
4.  Once done, the model is saved automatically.

### 2. Testing
1.  Go to the **"Test"** section (or upload a test image via API).
2.  The system will return an image with:
    *   **Red Box**: Around the defect.
    *   **Score**: How bad the defect is.

---

## 📂 File Structure

*   `app.py`: The web server (Flash) that handles uploads and talks to the UI.
*   `ml_engine.py`: The AI logic. **Read the comments in this file for a detailed explanation of each step.**
*   `run.sh`: The startup script.
*   `static/results`: Where the heatmap images are saved.
*   `models/`: Where the trained brain (`model.pkl`) is stored.
