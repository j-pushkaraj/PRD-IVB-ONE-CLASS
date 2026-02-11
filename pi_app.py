import os
import cv2
import time
import threading
from flask import Flask, render_template, Response, request, jsonify
import requests

app = Flask(__name__)

# Configuration
IMAGE_FOLDER = 'static/images'
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# Global variables for camera
camera = None
lock = threading.Lock()

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
    return camera

def generate_frames():
    global camera
    while True:
        with lock:
            if camera is None:
                camera = cv2.VideoCapture(0)
            success, frame = camera.read()
            if not success:
                break
            else:
                ret, buffer = cv2.imencode('.jpg', frame)
                frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    images = os.listdir(IMAGE_FOLDER)
    return render_template('pi_index.html', images=images)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/capture', methods=['POST'])
def capture():
    global camera
    with lock:
        if camera is None:
             # Try to re-initialize if lost
            camera = cv2.VideoCapture(0)
        success, frame = camera.read()
        if success:
            timestamp = int(time.time())
            filename = f"capture_{timestamp}.jpg"
            filepath = os.path.join(IMAGE_FOLDER, filename)
            cv2.imwrite(filepath, frame)
            return jsonify({"status": "success", "filename": filename})
    return jsonify({"status": "error", "message": "Failed to capture image"}), 500

@app.route('/auto_capture_start', methods=['POST'])
def auto_capture_start():
    # Placeholder for starting a background thread for auto capture
    # In a real scenario, we'd start a thread that captures every X seconds
    return jsonify({"status": "info", "message": "Auto capture not fully implemented yet, use manual capture."})

@app.route('/delete/<filename>', methods=['POST'])
def delete_image(filename):
    filepath = os.path.join(IMAGE_FOLDER, filename)
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "error", "message": "File not found"}), 404

@app.route('/transfer', methods=['POST'])
def transfer_images():
    target_ip = request.json.get('target_ip')
    if not target_ip:
        return jsonify({"status": "error", "message": "Target IP required"}), 400
    
    # Training Server URL
    # Server app.py runs on 5001 usually, or user can configure. Let's assume 5001 based on app.py content.
    url = f"http://{target_ip}:5001/upload_images"
    
    images = [f for f in os.listdir(IMAGE_FOLDER) if f.endswith(('.jpg', '.png'))]
    if not images:
        return jsonify({"status": "error", "message": "No images to transfer"}), 400

    files_to_send = []
    opened_files = []
    
    try:
        # Prepare files for multipart upload
        for img_name in images:
            file_path = os.path.join(IMAGE_FOLDER, img_name)
            f = open(file_path, 'rb')
            opened_files.append(f)
            # 'files' is the key expected by the server
            files_to_send.append(('files', (img_name, f, 'image/jpeg')))
            
        print(f"Transferring {len(files_to_send)} images to {url}...")
        response = requests.post(url, files=files_to_send, timeout=30)
        
        if response.status_code == 200:
            return jsonify({
                "status": "completed", 
                "transferred": len(images), 
                "server_response": response.json()
            })
        else:
            return jsonify({
                "status": "error", 
                "message": f"Server error: {response.text}"
            }), 500
            
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        # Close all file handles
        for f in opened_files:
            f.close()

@app.route('/receive_model', methods=['POST'])
def receive_model():
    if 'model' not in request.files:
        return jsonify({"error": "No model file part"}), 400
    
    file = request.files['model']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    try:
        models_dir = 'models'
        os.makedirs(models_dir, exist_ok=True)
        save_path = os.path.join(models_dir, 'model.pkl')
        file.save(save_path)
        return jsonify({"message": "Model received and saved successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to save model: {str(e)}"}), 500

# Chunked Transfer Endpoints
@app.route('/start_transfer', methods=['POST'])
def start_transfer():
    """Clear previous temp file to start new transfer."""
    try:
        temp_path = os.path.join('models', 'model.pkl.tmp')
        if os.path.exists(temp_path):
            os.remove(temp_path)
        os.makedirs('models', exist_ok=True)
        return jsonify({"status": "ready"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/append_chunk', methods=['POST'])
def append_chunk():
    """Append received chunk to temp file."""
    if 'chunk' not in request.files:
        return jsonify({"error": "No chunk"}), 400
    
    file = request.files['chunk']
    try:
        temp_path = os.path.join('models', 'model.pkl.tmp')
        # Append mode 'ab'
        with open(temp_path, 'ab') as f:
            f.write(file.read())
        return jsonify({"status": "appended"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/finish_transfer', methods=['POST'])
def finish_transfer():
    """Rename temp file to final model name."""
    try:
        temp_path = os.path.join('models', 'model.pkl.tmp')
        final_path = os.path.join('models', 'model.pkl')
        
        if os.path.exists(final_path):
            os.remove(final_path)
            
        os.rename(temp_path, final_path)
        return jsonify({"status": "completed"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run on 0.0.0.0 to be accessible from network
    app.run(host='0.0.0.0', port=5003, debug=True)
