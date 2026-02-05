# Pi Capture Station

This is the Pi-side application for the Edge AI Pipeline. It provides a web interface to capture images, transfer them to a central training server, and receive trained models for deployment.

## Features

-   **Live Video Feed**: Monitor the camera stream in real-time.
-   **Image Capture**: Capture single images or use auto-capture mode.
-   **Gallery Management**: View and delete captured images.
-   **Data Transfer**: Batch transfer captured images to the Training Server.
-   **Model Deployment**: Endpoint to receive and update the trained anomaly detection model.

## Setup

### Prerequisites

-   Raspberry Pi (or Mac/Linux machine)
-   Python 3.7+
-   Camera module or Webcam

### Installation

1.  Clone the repository:
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  Create and activate a virtual environment:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  Install dependencies:
    ```bash
    pip install flask opencv-python requests
    ```

## Usage

1.  Start the application:
    ```bash
    python app.py
    ```

2.  Open your browser and navigate to:
    -   `http://localhost:5003` (Local)
    -   `http://<pi-ip-address>:5003` (Network)

### Workflow

1.  **Capture**: Use the "Capture Single" or "Auto Capture" buttons to collect training data.
2.  **Transfer**: Click "Transfer All", enter the IP address of your Training Server (running the `new-capture-ui` backend), and start the transfer.
3.  **Train**: Go to the Training Server UI to train the model.
4.  **Deploy**: Deploy the model from the Training Server. The Pi will automatically receive and save it to `models/model.pkl`.

## API Endpoints

### `POST /transfer`
Initiates the transfer of all images in `static/images` to the target server.
-   **Body**: `{"target_ip": "192.168.x.x"}`
-   **On Success**: Returns count of transferred images.

### `POST /receive_model`
Endpoint to receive a trained model file.
-   **Payload**: Multipart file with key `model`.
-   **Action**: Saves the file to `models/model.pkl`.

## License
MIT
