
# import unittest
# import os
# import sys
# import numpy as np
# import cv2
# from unittest.mock import MagicMock, patch

# # Add src to path
# sys.path.append(os.path.join(os.getcwd(), 'src'))

# # Mock heavier modules to avoid initialization during import
# # We use patch.dict to temporarily inject mocks into sys.modules
# # preventing the actual modules from interfering or slowing down import.
# with patch.dict(sys.modules):
#     # Create Mocks for the modules we want to bypass
#     mock_engine = MagicMock()
#     sys.modules['ml.engine'] = mock_engine
    
#     # We also need to mock ml.depth as it loads models too
#     mock_depth = MagicMock()
#     sys.modules['ml.depth'] = mock_depth
    
#     # We allow ml.preprocessing to be "real" or mocked? 
#     # Let's mock it too since we mock the state.preprocessor usage anyway.
#     sys.modules['ml.preprocessing'] = MagicMock()
    
#     # Import main AFTER patching
#     from app.main import app, state

# class TestAppIntegration(unittest.TestCase):
#     def setUp(self):
#         self.client = app.test_client()
#         self.results_dir = 'data/results'
#         os.makedirs(self.results_dir, exist_ok=True)
        
#         # Mock model and preprocessor
#         state.model = MagicMock()
#         state.preprocessor = MagicMock()
#         state.depth_estimator = MagicMock()
        
#         # Mock Preprocessor to return a gray image (100, 100, 100)
#         # RGB image, 224x224
#         self.mock_img = np.full((224, 224, 3), 100, dtype=np.uint8)
#         state.preprocessor.process.return_value = self.mock_img
        
#         # Mock Depth Estimator (return zeros)
#         state.depth_estimator.estimate.return_value = np.zeros((224, 224), dtype=np.float32)
        
#         # Mock Model
#         # Max score = 10.0
#         state.model.max_score = 10.0
        
#     def test_defect_marking(self):
#         # 1. Setup Anomaly Map
#         # Create a map that has a localized "defect" in the center
#         # Background = 0
#         anomaly_map = np.zeros((224, 224), dtype=np.float32)
#         # Defect at 100:150, 100:150 (50x50 box)
#         # Value = 20.0 (Threshold is 10.0 * 1.2 = 12.0) -> So this should be detected
#         anomaly_map[100:150, 100:150] = 20.0
        
#         # Determine Score (Max of map)
#         score = 20.0
        
#         state.model.predict.return_value = (score, anomaly_map)
        
#         # 2. Call /predict
#         # We need to send a file
#         data = {
#             'file': (open('tests/test_sensitivity.py', 'rb'), 'test.jpg') # Dummy file content, name matters
#         }
#         response = self.client.post('/predict', data=data, content_type='multipart/form-data')
        
#         self.assertEqual(response.status_code, 200)
#         json_data = response.get_json()
#         self.assertEqual(json_data['status'], 'DEFECT')
        
#         # 3. Verify Output Image
#         # Get the result filename from URL
#         res_url = json_data['image_url'] # /results/result_test.jpg
#         filename = res_url.split('/')[-1]
#         filepath = os.path.join(self.results_dir, filename)
        
#         self.assertTrue(os.path.exists(filepath))
        
#         # Load result image
#         # Note: cv2.imread loads as BGR
#         result_img = cv2.imread(filepath)
        
#         # Check for RED box.
#         # In RGB, we drew (255, 0, 0).
#         # OpenCV saves as BGR. So (255, 0, 0) RGB -> (0, 0, 255) BGR.
#         # So we expect Blue channel = 255, Green = 0, Red = 0?
#         # NO. 
#         # Python: cv2.rectangle(img_rgb, ..., (255, 0, 0), ...) -> Draws [255, 0, 0] in memory.
#         # Python: cv2.imwrite(..., cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR))
#         # RGB [255, 0, 0] -> BGR [0, 0, 255].
#         # File on disk has Blue=0, Green=0, Red=255.
#         # cv2.imread reads BGR.
#         # So loaded image pixel should be [0, 0, 255] (B, G, R).
        
#         # Let's check some pixels in the border of the box.
#         # The box is around 100:150.
#         # Thickness is 2.
        
#         # Check a pixel that should be red.
#         # Since we can't easily predict exact pixel due to resizing/rounding, let's just search for ANY pure red pixel.
#         # Pure red in BGR is [0, 0, 255].
#         # However, due to JPEG compression or antialiasing or 'addWeighted' overlay, it might not be pure 255.
#         # But we draw the rectangle AFTER the overlay. So it should be solid color on top.
        
#         # Check if there are pixels with High Red and Low Blue/Green
#         red_pixels = (result_img[:, :, 2] > 200) & (result_img[:, :, 0] < 50) & (result_img[:, :, 1] < 50)
#         num_red_pixels = np.sum(red_pixels)
        
#         print(f"Found {num_red_pixels} red pixels.")
#         self.assertTrue(num_red_pixels > 100, "Should have drawn a red box")

# if __name__ == '__main__':
#     unittest.main()






import unittest
import os
import sys
import numpy as np
import cv2
from io import BytesIO
from unittest.mock import MagicMock, patch

# --------------------------------------------------
# Add src to path
# --------------------------------------------------
sys.path.append(os.path.join(os.getcwd(), 'src'))

# --------------------------------------------------
# Mock heavy modules BEFORE importing app
# --------------------------------------------------
with patch.dict(sys.modules):
    sys.modules['ml.engine'] = MagicMock()
    sys.modules['ml.depth'] = MagicMock()
    sys.modules['ml.preprocessing'] = MagicMock()

    from app.main import app, state


class TestAppIntegration(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        self.results_dir = 'data/results'
        os.makedirs(self.results_dir, exist_ok=True)

        # Mock app state
        state.model = MagicMock()
        state.preprocessor = MagicMock()
        state.depth_estimator = MagicMock()

        # Mock preprocessed image (RGB)
        self.mock_img = np.full((224, 224, 3), 100, dtype=np.uint8)
        state.preprocessor.process.return_value = self.mock_img

        # Mock depth output
        state.depth_estimator.estimate.return_value = np.zeros(
            (224, 224), dtype=np.float32
        )

        # Mock model threshold
        state.model.max_score = 10.0

    def test_defect_marking(self):
        # --------------------------------------------------
        # Create synthetic anomaly map
        # --------------------------------------------------
        anomaly_map = np.zeros((224, 224), dtype=np.float32)
        anomaly_map[100:150, 100:150] = 20.0  # defect region
        score = 20.0

        state.model.predict.return_value = (score, anomaly_map)

        # --------------------------------------------------
        # Send request with in-memory file (Pi-safe)
        # --------------------------------------------------
        data = {
            'file': (BytesIO(b'dummy image data'), 'test.jpg')
        }

        response = self.client.post(
            '/predict',
            data=data,
            content_type='multipart/form-data'
        )

        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data['status'], 'DEFECT')

        # --------------------------------------------------
        # Verify output image exists
        # --------------------------------------------------
        res_url = json_data['image_url']
        filename = res_url.split('/')[-1]
        filepath = os.path.join(self.results_dir, filename)

        self.assertTrue(os.path.exists(filepath))

        # --------------------------------------------------
        # Verify red defect box drawn
        # --------------------------------------------------
        result_img = cv2.imread(filepath)

        red_pixels = (
            (result_img[:, :, 2] > 200) &  # Red channel
            (result_img[:, :, 0] < 50) &   # Blue channel
            (result_img[:, :, 1] < 50)     # Green channel
        )

        num_red_pixels = np.sum(red_pixels)
        print(f"Found {num_red_pixels} red pixels")

        self.assertTrue(
            num_red_pixels > 100,
            "Red defect bounding box should be present"
        )


if __name__ == '__main__':
    unittest.main()
