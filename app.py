from flask import Flask, render_template, request, jsonify
import os
import threading
import time
import zipfile
from ml_engine import AnomalyDetector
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

@app.route('/deploy', methods=['POST'])
def deploy_model():
    """
    Send model to Pi.
    """
    import requests
    pi_ip = request.json.get('pi_ip')
    if not pi_ip:
        return jsonify({"error": "IP address required"}), 400
    
    model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
    if not os.path.exists(model_path):
        return jsonify({"error": "No trained model found"}), 400

    try:
        # 0. Start Transfer
        print(f"[INFO] Initializing transfer to {pi_ip}...")
        requests.post(f"http://{pi_ip}:5003/start_transfer", timeout=10)
        
        # 1. Send Chunks
        CHUNK_SIZE = 10 * 1024 * 1024  # 10 MB
        file_size = os.path.getsize(model_path)
        chunks_count = (file_size // CHUNK_SIZE) + 1
        
        print(f"[INFO] Starting transfer of {file_size / (1024*1024):.2f} MB in {chunks_count} chunks...")
        
        with open(model_path, 'rb') as f:
            for i in range(chunks_count):
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break
                
                # Send chunk
                response = requests.post(
                    f"http://{pi_ip}:5003/append_chunk", 
                    files={'chunk': chunk}, 
                    timeout=60
                )
                if response.status_code != 200:
                    raise Exception(f"Chunk upload failed: {response.text}")
                
                print(f"[PROGRESS] Sent chunk {i+1}/{chunks_count}...")
        
        # 2. Finish Transfer
        print("[INFO] Finalizing transfer...")
        response = requests.post(f"http://{pi_ip}:5003/finish_transfer", timeout=30)
        
        if response.status_code == 200:
            return jsonify({"message": f"Model successfully sent to {pi_ip}"})
        else:
            return jsonify({"error": f"Pi rejected completion: {response.text}"}), 500
            
    except Exception as e:
        print(f"[ERROR] Transfer failed: {e}")
        return jsonify({"error": f"Failed to connect to Pi: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
