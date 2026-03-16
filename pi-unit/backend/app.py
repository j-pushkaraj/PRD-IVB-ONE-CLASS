import os
import cv2
import time
import threading
from flask import Flask, Response, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import shutil
from werkzeug.utils import secure_filename
import atexit
import sqlite3

from init_db import init_db, DB_PATH
init_db() # Ensure DB is created on startup
try:
    from picamera2 import Picamera2
    from libcamera import controls
    HAS_PICAMERA = True
except ImportError:
    HAS_PICAMERA = False
    print("[WARNING] picamera2 not found. Running in MOCK mode.")

from ml_engine import AnomalyDetector
import numpy as np

# --------------------------------------------------
# Mock Camera for Mac/PC
# --------------------------------------------------
class MockCamera:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.is_opened = self.cap.isOpened()
        if not self.is_opened:
            print("[WARNING] No webcam found. Generating test pattern.")
            
    def capture_array(self):
        # 1. Try webcam
        if self.is_opened:
            ret, frame = self.cap.read()
            if ret:
                return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 2. Fallback to test pattern
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        # Draw some techy stuff for the mock
        cv2.putText(frame, "MOCK CAMERA MODE", (400, 300), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        cv2.putText(frame, "NO HARDWARE FOUND", (460, 360), cv2.FONT_HERSHEY_SIMPLEX, 1, (100, 100, 100), 2)
        # Add a moving bar for "liveness"
        bar_pos = int((time.time() * 200) % 1200)
        cv2.rectangle(frame, (bar_pos, 0), (bar_pos + 50, 720), (50, 50, 50), -1)
        return frame

    def stop(self):
        if self.is_opened:
            self.cap.release()
    def close(self): pass
    def start(self): pass
    def configure(self, *args, **kwargs): pass
    def set_controls(self, *args, **kwargs): pass
    def create_still_configuration(self, *args, **kwargs): return None

# --------------------------------------------------
# Flask app (API only)
# --------------------------------------------------
app = Flask(__name__, static_folder="../frontend/static")
CORS(app) # Enable CORS for all routes

# Initialize ML Engine
detector = AnomalyDetector()
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models/model.pkl")
<<<<<<< HEAD

if os.path.exists(MODEL_PATH):
    detector.load_model(MODEL_PATH)
else:
    print(f"[INFO] No model found at {MODEL_PATH}. Waiting for first sync from Laptop.")

=======
detector.load_model(MODEL_PATH)
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)

# --------------------------------------------------
# Paths
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "../frontend/static/images"))
os.makedirs(IMAGE_FOLDER, exist_ok=True)
print(f"[INIT] Image folder is: {IMAGE_FOLDER}")
print(f"[INIT] Mode: {'PICAMERA' if HAS_PICAMERA else 'MOCK'}")

# --------------------------------------------------
# Camera globals
# --------------------------------------------------
picam = None
lock = threading.Lock()
streaming_active = False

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
        try:
            if HAS_PICAMERA:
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
                print("[INFO] Picamera2 initialized and started.")
            else:
                picam = MockCamera()
                print("[INFO] MockCamera initialized.")
        except Exception as e:
            print(f"[ERROR] Camera initialization failed: {e}")
            picam = None
    return picam

def stop_camera_internal():
    global picam, auto_capture_active, streaming_active
    # Stop all loops FIRST
    auto_capture_active = False
    streaming_active = False
    
    with lock:
        if picam is not None:
            try:
                picam.stop()
                if hasattr(picam, 'close'):
                    picam.close()
                print("[INFO] Camera hardware released successfully.")
            except Exception as e:
                print(f"[ERROR] Failed to release hardware: {e}")
            finally:
                picam = None

# Register global cleanup
import signal
import sys

def handle_exit(signum, frame):
    print(f"[INFO] Caught signal {signum}, cleaning up...")
    stop_camera_internal()
    sys.exit(0)

signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)
atexit.register(stop_camera_internal)

# --------------------------------------------------
# Capture logic (USED BY MANUAL + AUTO)
# --------------------------------------------------
def do_capture():
    with lock:
        cam = get_camera()
        if cam is None:
            raise Exception("Camera not available")
        frame = cam.capture_array()

        timestamp = int(time.time())
        filename = f"capture_{timestamp}.jpg"
        filepath = os.path.join(IMAGE_FOLDER, filename)

        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, frame_bgr)
        
        # Save to database
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Images (filename) VALUES (?)", (filename,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[DB WARNING] Could not insert {filename}: {e}")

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
# Video stream replaced with stateless Snapshot
# --------------------------------------------------
last_frame_bytes = None
last_frame_time = 0

@app.route("/snapshot")
def snapshot():
    """Returns a single annotated JPEG frame per HTTP GET request."""
    global last_frame_bytes, last_frame_time
    
    # Ensure camera is alive
    if picam is None:
        return Response(status=503)
        
    # Rate limit: max 10 FPS (100ms) even if lock is free
    now = time.time()
    if now - last_frame_time < 0.1 and last_frame_bytes:
        return Response(last_frame_bytes, mimetype="image/jpeg")
        
    acquired = lock.acquire(blocking=False)
    if not acquired:
        if last_frame_bytes:
            return Response(last_frame_bytes, mimetype="image/jpeg")
        return Response(status=503)

    try:
        cam = get_camera()
        if cam is None:
            return Response(status=503)
        frame = cam.capture_array()
        
        # Fast conversion to BGR for JPEG encoding
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        _, buffer = cv2.imencode(".jpg", frame_bgr)
        last_frame_bytes = buffer.tobytes()
        last_frame_time = time.time()

        return Response(
            last_frame_bytes,
            mimetype="image/jpeg"
        )
    except Exception as e:
        print(f"[ERROR] Snapshot failed: {e}")
        return Response(status=500)
    finally:
        lock.release()

# --------------------------------------------------
# API ROUTES
# --------------------------------------------------

@app.route("/")
def health_check():
    return jsonify({"status": "Backend running"})

<<<<<<< HEAD
def get_system_stats():
    """Helper to get CPU, Memory and Temp without heavy dependencies."""
    import os
    # CPU Load (1 min average)
    try:
        load = os.getloadavg()[0]
        # Normalize to 0-100 (assuming 4 cores for Pi 5)
        cpu = min(100, (load / 4) * 100)
    except:
        cpu = 0

    # Memory
    try:
        with open('/proc/meminfo', 'r') as f:
            lines = f.readlines()
        total = int(lines[0].split()[1])
        free = int(lines[1].split()[1])
        mem = ((total - free) / total) * 100
    except:
        mem = 0

    # Temp (Pi Specific)
    temp = 0
    try:
        if os.path.exists('/sys/class/thermal/thermal_zone0/temp'):
             with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                 temp = int(f.read()) / 1000
    except:
        pass

    return {"cpu": round(cpu, 1), "memory": round(mem, 1), "temp": round(temp, 1)}

@app.route("/api/system_stats")
def system_stats_route():
    return jsonify(get_system_stats())

=======
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
@app.route("/api/status")
def api_status():
    """Combined health check for frontend."""
    # DO NOT call get_camera() here, it causes unintended re-initialization
    # Just check if the global object exists
    camera_ok = picam is not None
            
    model_ready = os.path.exists(MODEL_PATH)
    
    return jsonify({
        "backend": True,
        "camera": camera_ok,
        "model_ready": model_ready
    })

@app.route("/start_camera", methods=["POST"])
def start_camera():
    """Wakes the camera hardware up from the frontend."""
    # Force camera init
    with lock:
        get_camera()
    return jsonify({"status": "success"})

@app.route("/stop_camera", methods=["POST"])
def stop_camera():
    """Explicitly release the camera hardware."""
    print("[INFO] Frontend requested stop_camera.")
    stop_camera_internal()
    return jsonify({"status": "success", "message": "Camera stopped"})

# ✅ MANUAL CAPTURE
@app.route("/capture", methods=["POST"])
def capture():
    try:
        filename = do_capture()
        print(f"[INFO] Captured image: {filename}")
        return jsonify({
            "status": "success",
            "filename": filename
        })
    except Exception as e:
        print(f"[ERROR] Capture failed: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route("/predict", methods=["POST"])
def predict():
    """Predict anomaly on a single image file."""
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    filename = secure_filename(file.filename)
    path = os.path.join(IMAGE_FOLDER, "inspect_" + filename)
    file.save(path)
    
    img = cv2.imread(path)
    if img is None:
        return jsonify({"error": "Failed to read image"}), 400
        
    # ML Prediction
    try:
        result = detector.predict(img)
        
        # EXPLICIT CASTING TO PREVENT SERIALIZATION ERRORS
        return jsonify({
            "status": "DEFECT" if bool(result["is_anomaly"]) else "GOOD",
            "is_anomaly": bool(result["is_anomaly"]),
            "score": float(result["score"]),
            "heatmap_url": str(result["heatmap_url"]),
            "threshold": float(detector.threshold)
        })
    except Exception as e:
        print(f"[ERROR] Inference failed: {e}")
        return jsonify({"error": str(e)}), 500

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
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT filename FROM Images ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        images = [row[0] for row in rows]
        conn.close()
        return jsonify({"images": images})
    except Exception as e:
        print(f"[ERROR] db dataset-list failed: {e}")
        return jsonify({"images": [], "error": str(e)}), 500

# Dataset count (for live counter)
@app.route("/dataset-count")
def dataset_count():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Images")
        count = cursor.fetchone()[0]
        conn.close()
        return jsonify({"count": count})
    except Exception as e:
        print(f"[ERROR] db dataset-count failed: {e}")
        return jsonify({"count": 0, "error": str(e)}), 500

# Delete image
@app.route("/delete/<filename>", methods=["POST"])
def delete_image(filename):
    path = os.path.join(IMAGE_FOLDER, filename)
    try:
        if os.path.exists(path):
            os.remove(path)
            
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Images WHERE filename = ?", (filename,))
        conn.commit()
        
        # Verify it was deleted from db
        deleted_count = cursor.rowcount
        conn.close()
        
        if deleted_count > 0 or os.path.exists(path):
            return jsonify({"status": "success"})
        else:
            return jsonify({"status": "error", "message": "Not found"}), 404
            
    except Exception as e:
        print(f"[ERROR] delete_image failed: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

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
    
    temp_dir = os.path.join(BASE_DIR, "temp_upload_staging")
    zip_name = "dataset"
    zip_file = f"{zip_name}.zip"

    try:
        # 1. Get tracked filenames from database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT filename FROM Images")
        tracked_files = {row[0] for row in cursor.fetchall()}
        conn.close()

        # 2. Prepare staging directory
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        os.makedirs(temp_dir)

        # 3. Copy only tracked files that actually exist on disk
        count = 0
        for filename in tracked_files:
            src = os.path.join(IMAGE_FOLDER, filename)
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(temp_dir, filename))
                count += 1
        
        print(f"[INFO] Staged {count} files for upload (from {len(tracked_files)} tracked in DB)")

        # 4. Zip the staging directory
        if os.path.exists(zip_file):
            os.remove(zip_file)
            
        shutil.make_archive(zip_name, 'zip', temp_dir)
        
        # 5. Upload
        if not os.path.exists(zip_file):
             return jsonify({"error": "Failed to create zip file"}), 500

        with open(zip_file, "rb") as f:
            files = {'files': (zip_file, f)}
            res = requests.post(f"{laptop_url}/upload_images", files=files, timeout=120)
            
        if res.status_code == 200:
            return jsonify({"message": f"Transferred {count} images successfully", "details": res.json()})
        else:
            return jsonify({"error": "Upload failed", "details": res.text}), 500
            
    except Exception as e:
        print(f"[ERROR] upload_to_laptop failed: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        # Cleanup
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        if os.path.exists(zip_file):
            os.remove(zip_file)


@app.route("/receive_model", methods=["POST"])
def receive_model():
<<<<<<< HEAD
    print(f"[INFO] Incoming model transfer request started from: {request.remote_addr}...")
=======
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
    if 'model' not in request.files:
        return jsonify({"error": "No model file"}), 400
        
    file = request.files['model']
    file.save(MODEL_PATH)
    
<<<<<<< HEAD
    print(f"[INFO] Model file saved to {MODEL_PATH}. Reloading detector in background...")
    
    # Reload detector in a background thread to prevent timeout
    def reload_task():
        try:
            detector.load_model(MODEL_PATH)
            print("[INFO] Model reloaded successfully in background.")
        except Exception as e:
            print(f"[ERROR] Background model reload failed: {e}")

    threading.Thread(target=reload_task).start()
    
    return jsonify({"message": "Model received and saving initiated. Reloading in background."})
=======
    print(f"[INFO] Model file saved to {MODEL_PATH}. Reloading detector...")
    
    try:
        # Reload detector immediately
        detector.load_model(MODEL_PATH)
        return jsonify({"message": "Model received and reloaded successfully"})
    except Exception as e:
        print(f"[ERROR] Failed to reload model: {e}")
        return jsonify({"error": f"Model saved but reload failed: {str(e)}"}), 500
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)


@app.route("/check_model_status", methods=["GET"])
def check_model_status():
    exists = os.path.exists(MODEL_PATH)
    return jsonify({"exists": exists})

@app.route("/sync_model", methods=["POST"])
def sync_model():
    """
    Pull the latest model from the training server.
    """
    laptop_ip = request.json.get("laptop_ip")
    if not laptop_ip:
        return jsonify({"error": "Laptop IP required"}), 400

    server_url = f"http://{laptop_ip}:5001/download_model"
    
    try:
<<<<<<< HEAD
        response = requests.get(server_url, timeout=120)
=======
        response = requests.get(server_url, timeout=30)
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
        if response.status_code == 200:
            os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
            with open(MODEL_PATH, "wb") as f:
                f.write(response.content)
            
<<<<<<< HEAD
            print("[INFO] Model synced from laptop. Reloading detector in background...")
            
            # Reload in background
            def reload_task():
                detector.load_model(MODEL_PATH)
            threading.Thread(target=reload_task).start()
            
            return jsonify({"success": True, "message": "Model downloaded and reload started."})
=======
            # Reload detector
            detector.load_model(MODEL_PATH)
            return jsonify({"message": "Model synced successfully"})
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
        else:
            return jsonify({"error": f"Server error: {response.status_code}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------------------------------
# Runner
# --------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=False)









