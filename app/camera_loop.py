# app/camera_loop.py
import time
import cv2
import os
from camera.capture import capture_image
from app.utils import predict_image
from app.config import OUTPUT_DIR

WINDOW_NAME = "Inspection System"

def draw_status(frame, status, score, label=None):
    h, w, _ = frame.shape

    if status == "OK":
        color = (0, 255, 0)
        text = "OK TO DISPATCH"
    else:
        color = (0, 0, 255)
        text = f"NOT OK - DEFECT: {label.upper()}"

    cv2.rectangle(frame, (0, 0), (w, 80), color, -1)
    cv2.putText(
        frame,
        text,
        (20, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.4,
        (255, 255, 255),
        3
    )

    cv2.putText(
        frame,
        f"Score: {score:.2f}",
        (w - 280, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2
    )

    return frame


def main():
    print("[INFO] Camera loop started (PI MODE)")
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_FULLSCREEN)

    while True:
        img_path = capture_image(OUTPUT_DIR)

        frame = cv2.imread(img_path)
        if frame is None:
            continue

        result = predict_image(img_path)

        frame = draw_status(
            frame,
            result["status"],
            result["score"],
            result.get("label")
        )

        cv2.imshow(WINDOW_NAME, frame)

        # Press Q to exit manually
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        time.sleep(0.2)

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
