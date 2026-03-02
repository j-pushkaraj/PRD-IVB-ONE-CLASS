import os
import cv2
import time
import threading
from flask import Flask, Response, request, jsonify, send_from_directory
import requests
from picamera2 import Picamera2
from libcamera import controls

# --------------------------------------------------
# Flask app (API only)
# --------------------------------------------------
app = Flask(__name__)

# --------------------------------------------------
# Paths
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_FOLDER = os.path.join(BASE_DIR, "../frontend/static/images")
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# --------------------------------------------------
# Camera globals
# --------------------------------------------------
picam = None
lock = threading.Lock()

# --------------------------------------------------
# Auto capture globals
# --------------------------------------------------
auto_capture_active = False
auto_capture_interval = 1  # seconds (1 image per second)
auto_capture_thread = None

# --------------------------------------------------
# Camera init (lazy)
# --------------------------------------------------
def get_camera():
    global picam
    if picam is None:
        picam = Picamera2()
        picam.configure(
            picam.create_still_configuration(
                main={"size": (1280, 720)}
            )
        )
        picam.set_controls({
            "AfMode": controls.AfModeEnum.Continuous
        })
        picam.start()
    return picam

# --------------------------------------------------
# Capture logic (USED BY MANUAL + AUTO)
# --------------------------------------------------
def do_capture():
    with lock:
        cam = get_camera()
        frame = cam.capture_array()

        timestamp = int(time.time())
        filename = f"capture_{timestamp}.jpg"
        filepath = os.path.join(IMAGE_FOLDER, filename)

        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, frame_bgr)

        return filename

# --------------------------------------------------
# Auto capture loop
# --------------------------------------------------
def auto_capture_loop():
    global auto_capture_active
    while auto_capture_active:
        try:
            do_capture()
        except Exception as e:
            print("Auto-capture error:", e)
        time.sleep(auto_capture_interval)

# --------------------------------------------------
# Video stream
# --------------------------------------------------
def generate_frames():
    while True:
        with lock:
            cam = get_camera()
            frame = cam.capture_array()
            frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            _, buffer = cv2.imencode(".jpg", frame_bgr)
            frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes +
            b"\r\n"
        )
        time.sleep(0.05)

# --------------------------------------------------
# API ROUTES
# --------------------------------------------------

@app.route("/")
def health():
    return jsonify({"status": "Backend running"})

@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# ✅ MANUAL CAPTURE
@app.route("/capture", methods=["POST"])
def capture():
    try:
        filename = do_capture()
        return jsonify({
            "status": "success",
            "filename": filename
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# ✅ AUTO CAPTURE TOGGLE
@app.route("/toggle_auto_capture", methods=["POST"])
def toggle_auto_capture():
    global auto_capture_active, auto_capture_thread

    auto_capture_active = not auto_capture_active

    if auto_capture_active:
        auto_capture_thread = threading.Thread(
            target=auto_capture_loop,
            daemon=True
        )
        auto_capture_thread.start()

    return jsonify({
        "status": "success",
        "active": auto_capture_active
    })

# Dataset list
@app.route("/dataset-list")
def dataset_list():
    images = sorted(
        [f for f in os.listdir(IMAGE_FOLDER) if f.endswith(".jpg")],
        reverse=True
    )
    return jsonify({"images": images})

# Dataset count (for live counter)
@app.route("/dataset-count")
def dataset_count():
    count = len([
        f for f in os.listdir(IMAGE_FOLDER)
        if f.endswith(".jpg")
    ])
    return jsonify({"count": count})

# Delete image
@app.route("/delete/<filename>", methods=["POST"])
def delete_image(filename):
    path = os.path.join(IMAGE_FOLDER, filename)
    if os.path.exists(path):
        os.remove(path)
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 404

# Serve images
@app.route("/static/images/<path:filename>")
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)


# --------------------------------------------------
# LAPTOP INTERACTION (Training & Deployment)
# --------------------------------------------------
MODEL_FOLDER = "models"
os.makedirs(MODEL_FOLDER, exist_ok=True)

@app.route("/upload_to_laptop", methods=["POST"])
def upload_to_laptop():
    laptop_ip = request.json.get("laptop_ip")
    if not laptop_ip:
        return jsonify({"error": "Laptop IP required"}), 400

    laptop_url = f"http://{laptop_ip}:5001"
    
    try:
        # 1. Zip Images
        import shutil
        # Ensure we have a clean zip
        if os.path.exists("dataset.zip"):
            os.remove("dataset.zip")
            
        shutil.make_archive("dataset", 'zip', IMAGE_FOLDER)
        
        # 2. Upload
        if not os.path.exists("dataset.zip"):
             return jsonify({"error": "Failed to create zip file"}), 500

        with open("dataset.zip", "rb") as f:
            files = {'files': ('dataset.zip', f)}
            # Increased timeout for large uploads
            res = requests.post(f"{laptop_url}/upload_images", files=files, timeout=120)
            
        if res.status_code == 200:
            return jsonify({"message": "Images transferred successfully", "details": res.json()})
        else:
            return jsonify({"error": "Upload failed", "details": res.text}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/receive_model", methods=["POST"])
def receive_model():
    if 'model' not in request.files:
        return jsonify({"error": "No model file"}), 400
        
    file = request.files['model']
    file.save(os.path.join(MODEL_FOLDER, "model.pkl"))
    
    # Here we could trigger a state update that the frontend polls for
    # For now, just return success
    return jsonify({"message": "Model received successfully"})

@app.route("/check_model_status", methods=["GET"])
def check_model_status():
    model_path = os.path.join(MODEL_FOLDER, "model.pkl")
    exists = os.path.exists(model_path)
    # Check modification time to give "freshness" if needed, but existence is enough for now
    return jsonify({"exists": exists})

# --------------------------------------------------
# Runner
# --------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=False)









