# 🧠 Self Learning Vision System  
### Industrial Anomaly Detection using One-Class Learning (PaDiM)

A full-stack AI application for **visual anomaly detection** in industrial systems.  
The model is trained using **only good / normal images** and detects defects in unseen samples using deep learning and computer vision.

---

## 🚀 Features

- 📸 Upload images or capture from camera
- 🧠 One-Class Learning (PaDiM – ResNet18)
- 🏭 Train using only normal images
- 🔍 Test / analyze new images
- 🌈 Anomaly heatmaps & depth visualization
- 📊 Automatic threshold calculation
- 🔄 Seamless UI flow (Train → Test → Result)
- 💻 React + Tailwind frontend
- 🐍 Flask + PyTorch backend

---


---

## ⚙️ Prerequisites

Ensure the following are installed:

- Python **3.9+**
- Node.js **18+**
- npm
- Git
- Webcam (optional)

---

## 🐍 Backend Setup (Flask + ML)

### 1️⃣ Navigate to backend folder
```bash
cd Backend
2️⃣ Create virtual environment
python -m venv venv

3️⃣ Activate virtual environment

Windows (PowerShell)

venv\Scripts\activate


Mac / Linux

source venv/bin/activate

4️⃣ Install dependencies
pip install -r requirements.txt


⚠️ First run may take time because the MiDaS depth model is downloaded automatically.

5️⃣ Run backend
python app/main.py


Backend will run on:

http://localhost:8000


Health check:

http://localhost:8000/status

🌐 Frontend Setup (React + Tailwind)
1️⃣ Navigate to frontend folder
cd Frontend

2️⃣ Install dependencies
npm install

3️⃣ Start frontend
npm run dev


Frontend will run on:

http://localhost:5173
│ └── tailwind.config.js
│
└── README.md


## 🗂️ Project Structure

PRD-IVB-ONE-CLASS/
│
├── Backend/
│ ├── app/
│ │ └── main.py
│ ├── ml/
│ │ ├── engine.py
│ │ ├── depth.py
│ │ ├── preprocessing.py
│ │ └── utils.py
│ ├── data/
│ │ ├── train/
│ │ └── results/
│ ├── models/
│ │ └── one_class_model.pkl
│ ├── requirements.txt
│ └── venv/
│
├── Frontend/
│ ├── src/
│ │ ├── components/
│ │ ├── pages/
│ │ ├── App.jsx
│ │ └── main.jsx
│ ├── index.html
│ ├── package.json


