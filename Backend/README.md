# PRD-IVB-ONE-CLASS

This project implements a One-Class Classification system for anomaly detection, likely focused on visual inspection tasks. It includes a machine learning pipeline and a web application interface.

## Project Structure

- `src/ml/`: Contains the core machine learning logic.
    - `engine.py`: Main engine for model operations.
    - `preprocessing.py`: Data preprocessing utilities.
    - `depth.py`: Depth processing logic.
- `src/app/`: Contains the web application.
    - `main.py`: Entry point for the web application.
    - `templates/`: HTML templates for the UI.
- `data/`: Directory for datasets (Git ignored).
- `models/`: Directory for saved models (Git ignored).
- `requirements.txt`: Python dependencies.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/j-pushkaraj/PRD-IVB-ONE-CLASS.git
    cd PRD-IVB-ONE-CLASS
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Running the Application
To start the web application reliably (bypassing potential pyenv issues):

**Option 1: Using the helper script (Recommended)**
```bash
./run.sh
```

**Option 2: Direct execution**
```bash
./venv/bin/python src/app/main.py
```

### ML Pipeline
(Add specific instructions for training or inference if applicable, e.g., using `src/ml/engine.py`)
