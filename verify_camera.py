from camera.capture import capture_image
import os

output_file = "test_image.jpg"
if os.path.exists(output_file):
    os.remove(output_file)

print("Attempting to capture image...")
try:
    capture_image(output_file)
    if os.path.exists(output_file):
        print(f"Success: {output_file} created.")
    else:
        print("Failure: File was not created.")
except Exception as e:
    print(f"Error during capture: {e}")
