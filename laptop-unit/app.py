from flask import Flask, render_template, request, jsonify, send_from_directory

import os
import threading
import time
import zipfile
import requests
from ml_engine import AnomalyDetector
import shutil
from werkzeug.utils import secure_filename

app = Flask(__name__)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(PROJECT_DIR, 'uploads')
MODEL_FOLDER = os.path.join(PROJECT_DIR, 'models')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['Result_FOLDER'] = os.path.join(PROJECT_DIR, 'static', 'results')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)
os.makedirs(app.config['Result_FOLDER'], exist_ok=True)

@app.after_request
def after_request(response):
    """Enable CORS for all domains."""
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Initialize ML Engine
detector = AnomalyDetector()

# Training State
training_state = {
    "is_training": False,
    "progress": 0,
    "status": "Idle"
}
last_pi_ip = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload_images', methods=['POST'])
def upload_images():
    """
    Endpoint for Pi to transfer images.
    Expects a zip file 'dataset.zip' to extract, or individual files.
    """
    print(f"\n[INFO] Received upload request from: {request.remote_addr}")
    global last_pi_ip
    last_pi_ip = request.remote_addr

    if 'files' not in request.files:
        print("[ERROR] No file part in the request")
        return jsonify({"error": "No files part"}), 400
    
    # Check if we have a dataset.zip
    file = request.files.get('files')
    if file and file.filename == 'dataset.zip':
        zip_path = os.path.join(app.config['UPLOAD_FOLDER'], 'dataset.zip')
        try:
            print(f"[INFO] Saving {file.filename} to {zip_path}...")
            file.save(zip_path)
            
            # Clear old images before extracting new ones
            print(f"[INFO] Clearing old files in {app.config['UPLOAD_FOLDER']}...")
            for item in os.listdir(app.config['UPLOAD_FOLDER']):
                item_path = os.path.join(app.config['UPLOAD_FOLDER'], item)
                if item == 'dataset.zip': continue # Keep the zip we just saved
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        os.unlink(item_path)
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                except Exception as e:
                    print(f"[WARNING] Failed to delete {item_path}: {e}")

            print(f"[INFO] Extracting {zip_path}...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(app.config['UPLOAD_FOLDER'])
            
            print("[SUCCESS] Dataset uploaded and extracted successfully!")
            return jsonify({"message": "Dataset uploaded and extracted successfully"}), 200
        except zipfile.BadZipFile:
            print("[ERROR] Bad zip file")
            return jsonify({"error": "Bad zip file"}), 400
        except Exception as e:
            print(f"[ERROR] Upload failed: {e}")
            return jsonify({"error": str(e)}), 500

    # Fallback to multiple file upload
    files = request.files.getlist('files')
    saved_count = 0
    for file in files:
        if file.filename == '':
            continue
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        saved_count += 1
        
    print(f"[INFO] Successfully received {saved_count} images (individual upload)")
    return jsonify({"message": f"Successfully received {saved_count} images", "count": saved_count}), 200

def run_training_task(data_dir, params):
    global training_state
    training_state["is_training"] = True
    training_state["status"] = "Initializing..."
    training_state["progress"] = 0
    
    # Callback to update status from ML Engine
    def progress_cb(message, percent):
        global training_state
        training_state["status"] = message
        training_state["progress"] = percent
        # time.sleep(0.1) # Optional throttle
    
    try:
        # Check if we have Model Path
        model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
        
        # Pass logic to detector with callback
        result = detector.train(data_dir, params, callback=progress_cb)
        
        if result.get("status") == "error":
            raise Exception(result.get("message", "Training failed"))
            
        # Finalization
        training_state["progress"] = 98
        training_state["status"] = "Saving Model to Disk..."
        
        detector.save_model(model_path)
        
        training_state["progress"] = 100
        training_state["status"] = f"Training Complete ({result.get('images_processed')} images)"
        
        # Keep completed status for a moment
        time.sleep(2)
        
    except Exception as e:
        training_state["status"] = f"Error: {str(e)}"
    finally:
        training_state["is_training"] = False

@app.route('/train', methods=['POST'])
def start_training():
    """
    Trigger training process in background.
    """
    global training_state
    if training_state["is_training"]:
        return jsonify({"message": "Training already in progress"}), 400
    
    params = request.json.get('params', {})
    
    # Start thread
    thread = threading.Thread(target=run_training_task, args=(app.config['UPLOAD_FOLDER'], params))
    thread.start()
    
    return jsonify({"message": "Training started", "status": "started"})

@app.route('/status', methods=['GET'])
def get_status():
    global training_state
    return jsonify(training_state)

@app.route('/test', methods=['POST'])
def test_model():
    """
    Test individual image.
    """
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    filename = secure_filename(file.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], 'test_' + filename)
    file.save(path)
    
    try:
        if detector.memory_bank is None: 
            # Try load
            model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
            if os.path.exists(model_path):
                detector.load_model(model_path)
        
        result = detector.predict(path)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.route('/download_model', methods=['GET'])
def download_model():
    """Endpoint for Pi to pull the trained model."""
    print(f"[INFO] Received download_model request from: {request.remote_addr}")
    model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
    if not os.path.exists(model_path):
         return jsonify({"error": "No model found on laptop"}), 404
    return send_from_directory(MODEL_FOLDER, 'model.pkl', as_attachment=True)

@app.route('/push_model', methods=['POST'])
def push_model():
    global last_pi_ip
    
    # Allow manual override from frontend
    data = request.json or {}
    pi_ip = data.get('pi_ip') or last_pi_ip
    
    if not pi_ip or pi_ip == '127.0.0.1':
        return jsonify({"success": False, "error": "No valid Pi IP detected. Please enter it manually."}), 400
    
    model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
    if not os.path.exists(model_path):
        return jsonify({"success": False, "error": "No trained model found on laptop."}), 404
    
    try:
        pi_url = f"http://{pi_ip}:5003/receive_model"
        print(f"[INFO] Pushing model to Pi at {pi_url}...")
        with open(model_path, 'rb') as f:
            files = {'model': f}
            res = requests.post(pi_url, files=files, timeout=600)

        
        if res.status_code == 200:
            print(f"[SUCCESS] Model pushed successfully to {last_pi_ip}")
            return jsonify({"success": True, "message": f"Model pushed successfully to {last_pi_ip}"})
        else:
            print(f"[ERROR] Pi returned error: {res.text}")
            return jsonify({"success": False, "error": f"Pi returned error: {res.text}"}), 500
    except Exception as e:
        print(f"[ERROR] Failed to push model: {e}")
        return jsonify({"success": False, "error": f"Failed to push model: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
