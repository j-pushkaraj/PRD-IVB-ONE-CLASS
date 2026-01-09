from picamera2 import Picamera2
import cv2
import time

picam = Picamera2()
picam.configure(picam.create_still_configuration())
picam.start()

def capture_image(path):
    time.sleep(0.2)
    frame = picam.capture_array()
    cv2.imwrite(path, frame)
