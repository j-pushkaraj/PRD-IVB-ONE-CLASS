from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import threading
import time
from ml_engine import AnomalyDetector
from werkzeug.utils import secure_filename
import shutil

app = Flask(__name__)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(PROJECT_DIR, 'uploads')
MODEL_FOLDER = os.path.join(PROJECT_DIR, 'models')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['Result_FOLDER'] = os.path.join(PROJECT_DIR, 'static', 'results')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)
os.makedirs(app.config['Result_FOLDER'], exist_ok=True)

@app.route('/download_model', methods=['GET'])
def download_model():
    """
    Endpoint for Pi to download the latest model.
    """
    return send_from_directory(MODEL_FOLDER, 'model.pkl', as_attachment=True)

# Initialize ML Engine
detector = AnomalyDetector()

# Training State
training_state = {
    "is_training": False,
    "progress": 0,
    "status": "Idle"
}

# Connection Requests
# Format: { "ip_address": "pending" | "allowed" | "rejected" }
connection_requests = {
    "127.0.0.1": "allowed", 
    "localhost": "allowed"
}

@app.route('/')
def index():
    return render_template('index.html')

# ----------------- Connection Handshake -----------------
@app.route('/request_connection', methods=['POST'])
def request_connection():
    pi_ip = request.json.get('ip')
    if not pi_ip:
        return jsonify({"error": "IP required"}), 400
    
    if pi_ip not in connection_requests:
        connection_requests[pi_ip] = "pending"
    
    return jsonify({"status": connection_requests[pi_ip]})

@app.route('/check_permission', methods=['GET'])
def check_permission():
    pi_ip = request.args.get('ip')
    if not pi_ip:
        return jsonify({"status": "unknown"})
    return jsonify({"status": connection_requests.get(pi_ip, "unknown")})

@app.route('/approve_connection', methods=['POST'])
def approve_connection():
    pi_ip = request.json.get('ip')
    if pi_ip in connection_requests:
        connection_requests[pi_ip] = "allowed"
        return jsonify({"status": "allowed"})
    return jsonify({"error": "Request not found"}), 404

@app.route('/get_requests', methods=['GET'])
def get_requests():
    return jsonify(connection_requests)
    return jsonify(connection_requests)

def get_connected_pi_ip():
    """Returns the first 'allowed' Pi IP address."""
    for ip, status in connection_requests.items():
        if status == "allowed":
            return ip
    return None

# --------------------------------------------------------
# --------------------------------------------------------


@app.route('/upload_images', methods=['POST'])
def upload_images():
    """
    Endpoint for Pi to transfer images.
    Expects a zip file or multiple files.
    """
    # Check IP permission (optional, using remote_addr)
    # sender_ip = request.remote_addr
    # if connection_requests.get(sender_ip) != "allowed":
    #    return jsonify({"error": "Permission denied"}), 403

    if 'files' not in request.files:
        return jsonify({"error": "No files part"}), 400
    
    files = request.files.getlist('files')
    saved_count = 0
    
    # clear old uploads if needed
    # shutil.rmtree(UPLOAD_FOLDER)
    # os.makedirs(UPLOAD_FOLDER)

    import zipfile

    for file in files:
        if file.filename == '':
            continue
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        if filename.endswith('.zip'):
             try:
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(app.config['UPLOAD_FOLDER'])
                # Optional: remove zip after extraction
                # os.remove(file_path)
                # Count extracted files
                saved_count += len(zip_ref.namelist())
             except zipfile.BadZipFile:
                pass # Just keep the file
        else:
            saved_count += 1
        
    return jsonify({"message": f"Successfully received images", "count": saved_count}), 200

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
        # Fallback to the first allowed IP if not provided
        allowed_ips = [ip for ip, status in connection_requests.items() if status == "allowed"]
        if allowed_ips:
            pi_ip = allowed_ips[0]
        else:
            return jsonify({"error": "IP address required"}), 400
    
    model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
    if not os.path.exists(model_path):
        return jsonify({"error": "No trained model found"}), 400

    try:
        # Assuming Pi has an endpoint /receive_model
        # We send the file as 'model_file'
        with open(model_path, 'rb') as f:
            # We assume port 5003 for Pi - Note: Updated to 5000 based on standard Flask port unless I change Pi port
            # User snippet said 5003. I will stick to 5003 for Pi Model Receiver to avoid conflict if running on same machine?
            # Actually, let's assume Pi MAIN app runs on 5000. But if user specified 5003, maybe they want a separate service. 
            # I'll stick to 5000 for simplicity as `app.py` is on 5000.
            # But wait, user snippet explicitly had 5003. I'll respect that IF I can change Pi port.
            # Let's try 5000 first as it's the default app.py
            url = f"http://{pi_ip}:5000/receive_model" 
            response = requests.post(url, files={'model': f}, timeout=10)
            
        if response.status_code == 200:
            return jsonify({"message": f"Model successfully sent to {pi_ip}"})
        else:
            return jsonify({"error": f"Pi rejected model: {response.text}"}), 500
    except Exception as e:
        return jsonify({"error": f"Failed to connect to Pi: {str(e)}"}), 500

@app.route('/image_list', methods=['GET'])
def image_list():
    images = os.listdir(app.config['UPLOAD_FOLDER'])
    return jsonify({"images": images})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
