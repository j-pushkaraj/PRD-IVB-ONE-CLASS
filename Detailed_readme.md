# Detailed Setup & Operations Guide (PRD-IVB)

This guide provides technical depth for deploying the PRD-IVB system across different networks and ensuring hardware compatibility on the Raspberry Pi 5.

---

## 🌎 1. Remote Connectivity (Tailscale)

By default, the system works on a Local Area Network (LAN). To connect a **Pi in one location** to a **Laptop in another**, use **Tailscale**.

### Why Tailscale?
- It bypasses firewalls and complex router settings.
- It provides a constant "Magic IP" for each device.
- It is encrypted and secure.

### Setup Instructions:
1. **Install Tailscale:**
   - On the Laptop: Download from [tailscale.com](https://tailscale.com/download).
   - On the Raspberry Pi: Run `curl -fsSL https://tailscale.com/install.sh | sh`.
2. **Login:** Follow the prompts to log in both devices to the same account.
3. **Get IPs:**
   - Run `tailscale ip -4` on both devices.
   - Note the Laptop's Tailscale IP (e.g., `100.x.x.x`).
4. **Configuration in PRD-IVB:**
   - **On the Pi UI:** When transferring images or syncing models, use the **Tailscale IP** of the laptop instead of the local `192.168.x.x` address.
   - The system will naturally route the traffic through the secure tunnel.

<<<<<<< HEAD
⚡ **Optimization for Slow Connections (Relay Mode):**
If Tailscale is in Relay Mode (DERP), transfers will be very slow (1-2 Mbps).
- In the Laptop UI, the **timeout is set to 10 minutes** to allow these slow transfers to complete.
- The Pi backend will print `[INFO] Incoming model transfer request started...` as soon as the data begins arriving. Check the Pi terminal to confirm the link is active.

---

## 🚀 2. High-Speed Model Transfer (The "Pro" Way)

If the web-based "Push Model" is too slow or times out, use **rsync** over SSH. This is the fastest and most reliable method for large `model.pkl` files (often 100MB+).

### Using rsync (macOS/Linux):
Run this command from your **Laptop Terminal** (inside the `IVB-Project` folder):
```bash
rsync -avz --progress laptop-unit/models/model.pkl <USERNAME>@<PI_IP>:~/IVB/IVB-Project/pi-unit/backend/models/
```

### Using scp (Windows Native):
Windows has `scp` built-in to PowerShell and Command Prompt. Use this if you don't have `rsync`:
```powershell
scp laptop-unit/models/model.pkl <USERNAME>@<PI_IP>:~/IVB/IVB-Project/pi-unit/backend/models/
```

- **Replace `<USERNAME>`:** The username of your Raspberry Pi (run `whoami` on the Pi to find it. It is likely `innoai` or `pi`).
- **Replace `<PI_IP>`:** Your Pi's Tailscale or local IP.
- **Execution Directory:** Always run these commands from the root `IVB-Project` (or `PRD-IVB`) folder.
- **Why it's better:** These methods use SSH compression, can resume interrupted transfers, and are 10x faster than web-based uploads over slow relay networks.
- **Note:** If you use `rsync` or `scp`, you **do not** need to click "Push Model" in the web dashboard.

=======
>>>>>>> 962559c (Initial push to IVB-Project: merged laptop-unit and staging all files)
---

## 🍓 2. Raspberry Pi Hardware Parity

The Pi Unit is optimized for the **Raspberry Pi 5** using the **Picamera2** library. If hardware is missing, it falls back to a **Mock Camera**.

### Ensuring Pi Compatibility:
- **Camera Initialization:** The system uses `Picamera2` for low-latency stills. Ensure the camera is connected via the CSI ribbon cable.
- **Dependencies:** Always use `pi-unit/requirements/pi.txt`.
  ```bash
  pip install -r pi-unit/requirements/pi.txt
  ```
- **Libcamera Issue:** If you see `picamera2 not found`, ensure you have installed the official Raspberry Pi OS (64-bit) which includes `libcamera` support.
- **Performance Optimization:** 
  - The live feed is capped at **10 FPS** to reduce CPU heat.
  - The ML Engine resizes images to **224x224** and uses `WideResNet101_2` optimized for CPU inference.

---

## 🛠️ 3. Troubleshooting & Common Fixes

### Issue: "Run Inspection" Heatmap not loading
- **Cause:** Backend storage path mismatch or file permission.
- **Fix:** Ensure the `frontend/static/results` folder exists and is writable. The heatmap is always saved as `heatmap_latest.jpg`.

### Issue: 500 Serializer Error (NumPy)
- **Cause:** Flask cannot natively JSON serialize NumPy types (like `bool_` or `float32`).
- **Fix:** The provided source code explicitly casts results: `bool(is_anomaly)` and `float(score)`. If adding new metrics, ensure they are cast to standard Python types.

### Issue: Camera lagging more than 1 second
- **Cause:** Network congestion or CPU throttle.
- **Fix:** Toggle "Stop Live Feed" before running a heavy inspection. This frees up the hardware to focus exclusively on the AI inference task.

### Issue: "Port 5003 already in use"
- **Cause:** An old instance of the script is still running in the background.
- **Fix:**
  ```bash
  # Check for process
  lsof -i :5003
  # Kill it
  kill -9 <PID>
  ```

---

## 🔄 4. Manual Calibration
If the Anomaly Score is too high or too low:
1. Open `pi-unit/backend/ml_engine.py`.
2. Find `self.threshold = 5.0`.
3. Adjust this value (higher = less sensitive, lower = more sensitive).
4. Restart the backend.

---

**Happy Inspecting!** For any other logic changes, consult the `walkthrough.md` in the brain/artifacts folder.
