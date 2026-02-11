import os
import cv2
import time
import threading
from flask import Flask, render_template, Response, request, jsonify
import requests
from picamera2 import Picamera2
from libcamera import controls

app = Flask(__name__)

# Configuration
IMAGE_FOLDER = 'static/images'
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# Global variables for camera
picam = None
lock = threading.Lock()

def get_camera():
    global picam
    if picam is None:
        picam = Picamera2()
        picam.configure(picam.create_still_configuration(main={"size": (1280, 720)}))
        picam.set_controls({"AfMode": controls.AfModeEnum.Continuous})
        picam.start()
    return picam

def generate_frames():
    global picam
    while True:
        with lock:
            if picam is None:
                get_camera()
            frame = picam.capture_array()
            # Convert RGB (picamera2 default) to BGR for OpenCV encoding
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            ret, buffer = cv2.imencode('.jpg', frame_bgr)
            frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.05) # Small delay to prevent CPU hogging

@app.route('/')
def index():
    images = os.listdir(IMAGE_FOLDER)
    images.sort(reverse=True) # Show newest first
    return render_template('index.html', images=images)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/capture', methods=['POST'])
def capture():
    global picam
    with lock:
        if picam is None:
            get_camera()
        frame = picam.capture_array()
        if frame is not None:
            timestamp = int(time.time())
            filename = f"capture_{timestamp}.jpg"
            filepath = os.path.join(IMAGE_FOLDER, filename)
            # Convert RGB to BGR for saving
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            cv2.imwrite(filepath, frame_bgr)
            return jsonify({"status": "success", "filename": filename})
    return jsonify({"status": "error", "message": "Failed to capture image"}), 500

@app.route('/auto_capture_start', methods=['POST'])
def auto_capture_start():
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
    app.run(host='0.0.0.0', port=5000, debug=True)
