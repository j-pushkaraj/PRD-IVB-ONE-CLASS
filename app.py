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
    return render_template('index.html', images=images)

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
        os.remove(filepath)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "File not found"}), 404

@app.route('/transfer', methods=['POST'])
def transfer_images():
    target_ip = request.json.get('target_ip')
    if not target_ip:
        return jsonify({"status": "error", "message": "Target IP required"}), 400
    
    # Logic to loop through images and send them to the laptop's training_ui API
    # Assuming laptop listens on port 5001
    url = f"http://{target_ip}:5001/upload_images"
    
    success_count = 0
    errors = []
    
    images = [f for f in os.listdir(IMAGE_FOLDER) if f.endswith(('.jpg', '.png'))]
    
    for img_name in images:
        file_path = os.path.join(IMAGE_FOLDER, img_name)
        try:
            with open(file_path, 'rb') as f:
                files = {'file': (img_name, f, 'image/jpeg')}
                response = requests.post(url, files=files)
                if response.status_code == 200:
                    success_count += 1
                else:
                    errors.append(f"{img_name}: {response.status_code}")
        except Exception as e:
            errors.append(f"{img_name}: {str(e)}")

    return jsonify({"status": "completed", "transferred": success_count, "errors": errors})

if __name__ == '__main__':
    # Run on 0.0.0.0 to be accessible from network
    app.run(host='0.0.0.0', port=5003, debug=True)
