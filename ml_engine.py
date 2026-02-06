import os  # Load the library to interact with the operating system (like handling files)
import cv2  # Load OpenCV, the library for computer vision (processing images)
import numpy as np  # Load NumPy, a library for doing math with lists of numbers (arrays)
import pickle  # Load Pickle, a tool to save and load Python objects (like our model) to files
import torch  # Load PyTorch, the main AI/Deep Learning brain we are using
import torchvision.models as models  # Load pre-made AI models from PyTorch's collection
import torchvision.transforms as transforms  # Load tools to change/edit images (resize, rotate, etc.)
from PIL import Image  # Load the Pillow library to handle image files
from sklearn.neighbors import NearestNeighbors  # Load the "Nearest Neighbor" math tool to find similar items
from scipy.ndimage import gaussian_filter  # Load a tool to smooth out our heatmaps (make them look less blocky)

# =========================================================
# USER ADDED: IMAGE QUALITY & ALIGNMENT TOOLS
# These are helper tools to check if an image is good before we process it.
# =========================================================

def image_quality_ok(img, blur_thresh=80):
    """
    Checks if an image is too blurry. 
    It returns True if the image is sharp, and False if it is blurry.
    """
    # Convert the image to Black & White (Gray) because color doesn't matter for sharpness
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Calculate how "edgy" the image is. Blurry images have low variance (smooth numbers).
    # Sharp images have high variance (big jumps in numbers at edges).
    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
    
    # Check if the sharpness number is bigger than our threshold limit
    return blur > blur_thresh

def align_to_reference(img, ref):
    """
    Aligns the input image to match the angle/position of a reference image.
    This is like taking a crooked photo and straightening it out automatically.
    """
    # Convert both images to Black & White for simpler processing
    g1 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g2 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)

    # Initialize the ORB detector - it finds distinct "key points" (corners, dots) in the image
    orb = cv2.ORB_create(5000)
    
    # Find keypoints in the input image
    k1, d1 = orb.detectAndCompute(g1, None)
    # Find keypoints in the reference image
    k2, d2 = orb.detectAndCompute(g2, None)

    # If we couldn't find any points, we can't align them. Stop here.
    if d1 is None or d2 is None: return None, False

    # Create a matcher to find points that look the same in both images
    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    matches = bf.knnMatch(d1, d2, k=2)

    # Filter out bad matches. Keep only the ones that are very distinct.
    good = []
    for m, n in matches:
        if m.distance < 0.75 * n.distance:
            good.append(m)

    # If we have too few matching points (less than 20), we can't reliably align.
    if len(good) < 20: return None, False

    # Get the coordinates of the matching points in both images
    src = np.float32([k1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([k2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)

    # Calculate the "Homography Matrix" - the math formula to warp the first image to match the second
    H, _ = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    
    # If the math failed, return failure
    if H is None: return None, False

    # Perform the actual warping/straightening of the image
    aligned = cv2.warpPerspective(img, H, (ref.shape[1], ref.shape[0]))
    
    # Return the straightened image and a "Success" flag
    return aligned, True

def cad_compare(aligned_img, cad_edge, threshold=500):
    """
    Compares the edges of our image to a CAD drawing (Golden Reference).
    If they don't match well, it might be the wrong part or badly damaged.
    """
    # Convert to Gray
    gray = cv2.cvtColor(aligned_img, cv2.COLOR_BGR2GRAY)
    # Find the edges (outlines) in our image using the Canny algorithm
    edges = cv2.Canny(gray, 80, 160)
    # Subtract our edges from the CAD edges to see the difference
    diff = cv2.absdiff(edges, cad_edge)
    # Count how many pixels are different
    score = np.sum(diff > 0)
    # If difference is low enough (below threshold), it's a match!
    return score < threshold, score

# =========================================================
# CORE ML ENGINE (The Brain)
# This class handles training and predicting anomalies.
# =========================================================

class AnomalyDetector:
    def __init__(self, model_path=None):
        """
        This function runs when we create the AnomalyDetector.
        It sets up the AI components.
        """
        self.memory_bank = None  # This will store the features of "Good" images later
        self.threshold = 5.0     # The score limit. Above this = Defect. Below this = Good.
        
        # Check if we have a special AI chip (GPU/MPS) or if we need to use the CPU
        if torch.backends.mps.is_available():
             self.device = torch.device('mps')  # Use Mac's Neural Engine
        elif torch.cuda.is_available():
             self.device = torch.device('cuda') # Use Nvidia GPU
        else:
             self.device = torch.device('cpu')  # Use Standard CPU
        
        # Load the "Backbone" - a pre-trained Wide ResNet 101 model.
        # Think of this as a brain that already knows how to see shapes/textures.
        self.backbone = models.wide_resnet101_2(weights=models.Wide_ResNet101_2_Weights.IMAGENET1K_V1)
        self.backbone.to(self.device) # Move the brain to our AI chip
        self.backbone.eval()          # Set it to "Evaluation Mode" (don't learn, just see)
        
        # We need to steal information from inside the brain's layers.
        # This is where we prepare the storage for that stolen info.
        self.features = {}
        def get_hook(name):
            def hook(model, input, output):
                self.features[name] = output
            return hook
            
        # Attach "hooks" to Layer 2 and Layer 3 of the brain.
        # We want to know what the brain "thinks" at these specific stages.
        self.backbone.layer2.register_forward_hook(get_hook('layer2'))
        self.backbone.layer3.register_forward_hook(get_hook('layer3'))
        
        # Define how to prepare a standard image for the brain
        self.transform = transforms.Compose([
            transforms.Resize((320, 320)), # Shrink/Grow image to 320x320 pixels
            transforms.ToTensor(),         # Convert image to numbers (Tensor)
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]), # Adjust colors to match what the brain expects
        ])
        
        # HYPER-AUGMENTATION (The Magic Trick for Small Datasets)
        # This defines how we "Hallucinate" new images from your original ones.
        self.augment_transform = transforms.Compose([
            transforms.Resize((320, 320)),  # Resize first
            
            # Randomly rotate the image up to 45 degrees
            transforms.RandomRotation(degrees=45, fill=0),
            
            # Randomly flip it left-to-right (50% chance)
            transforms.RandomHorizontalFlip(p=0.5),
            
            # Randomly flip it upside-down (20% chance)
            transforms.RandomVerticalFlip(p=0.2), 
            
            # Randomly tilt the image (perspective change) to simulate different camera angles
            transforms.RandomPerspective(distortion_scale=0.2, p=0.4),
            
            # Randomly change brightness, contrast, and color slightly
            transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.1),
            
            # Randomly stretch or shear the image
            transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1), shear=15),
            
            # Randomly turn it black & white (10% chance)
            transforms.RandomGrayscale(p=0.1),
            
            # Blur it slightly (simulate bad focus)
            transforms.GaussianBlur(kernel_size=(5, 9), sigma=(0.1, 5)),
            
            # Convert to numbers
            transforms.ToTensor(),
            
            # Add random static "noise" (grain) to the image
            transforms.Lambda(lambda x: x + 0.01 * torch.randn_like(x) if torch.rand(1).item() < 0.5 else x),
            
            # Normalize colors
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

        # If we were given a saved model path, load it now
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def _embed(self, img, augment=False):
        """
        Helper function: Takes an image, runs it through the brain, 
        and returns the "Features" (what the brain sees).
        """
        # Convert BGR (OpenCV format) to RGB (Standard format)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # Convert to PIL Image object
        pil_img = Image.fromarray(img_rgb)
        
        # Choose: Hallucinate (augment) or just Standard transform?
        t = self.augment_transform if augment else self.transform
        
        # Prepare the image and send to GPU/CPU
        input_tensor = t(pil_img).unsqueeze(0).to(self.device)
        
        # Run the brain! (No gradient needed, we aren't training the brain itself)
        with torch.no_grad():
            _ = self.backbone(input_tensor)
            
        # Get the stolen info from Layer 2 and Layer 3
        f2 = self.features['layer2']
        f3 = self.features['layer3'] 
        
        # Resize Layer 3 info to match the size of Layer 2 info so we can stack them
        f3_resized = torch.nn.functional.interpolate(f3, size=f2.shape[-2:], mode='bilinear', align_corners=False)
        
        # Combine them into one big feature map
        features = torch.cat([f2, f3_resized], dim=1) 
        
        # Reshape the data to be a simple list of patch features
        features = features.permute(0, 2, 3, 1).cpu().numpy()
        patches = features.reshape(-1, features.shape[-1])
        
        # Return the feature patches and the shape (Height, Width)
        return patches, features.shape[1:]

    def _calculate_score(self, img):
        """
        Helper function: Calculates the anomaly heatmap for an image.
        """
        # Get features for this image
        patches, (h, w, c) = self._embed(img, augment=False)
        
        # Find how far each patch is from the nearest "Good" memory we have
        distances, _ = self.nn.kneighbors(patches)
        
        # Create a "Score Map" where higher number = more unique/weird
        score_map = distances.mean(axis=1).reshape(h, w)
        
        # Resize the map to cover the whole 320x320 area
        heatmap = cv2.resize(score_map, (320, 320))
        
        # Smooth it out nicely
        heatmap = gaussian_filter(heatmap, sigma=4)
        return heatmap

    def train(self, data_dir, params, callback=None):
        """
        The Main Training Function. 
        It reads images, hallucinates variations, and memorizes them.
        """
        print(f"Training 'Maximum Power' PatchCore on {data_dir}...")
        if callback: callback("Initializing Training...", 5)
        
        all_patches = [] # List to hold all the feature memories
        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp'} # Allowed file types
        
        # IMPORTANT: We will create 10 variations for every 1 real image!
        # This helps us learn a LOT from very little data.
        AUGMENTATIONS_PER_IMAGE = 10
        
        # Step 1: Find all images in the folder
        count = 0
        images = []
        for root, dirs, files in os.walk(data_dir):
            for file in files:
                if os.path.splitext(file)[1].lower() in valid_extensions and "test_" not in file:
                    path = os.path.join(root, file)
                    img = cv2.imread(path)
                    if img is not None:
                        # Optional: We could check quality here with image_quality_ok(img)
                        images.append(img)
                        count += 1

        if count == 0:
            return {"status": "error", "message": "No valid images found"}
            
        print(f"Extracting features from {count} images with {AUGMENTATIONS_PER_IMAGE}x Augmentation...")
        
        # Step 2: Loop through every image and process it
        for i, img in enumerate(images):
            # Update the progress bar for the user
            if callback:
                 percent = 10 + int(70 * (i / count))
                 callback(f"Processing Image {i+1}/{count} (Generating Variations...)", percent)

            # A. Process the REAL image
            patches, _ = self._embed(img, augment=False)
            all_patches.append(patches)
            
            # B. Hallucinate 50 variations and process them too
            for _ in range(AUGMENTATIONS_PER_IMAGE):
                patches_aug, _ = self._embed(img, augment=True)
                all_patches.append(patches_aug)
            
        # Combine all memories into one giant pile
        training_features = np.concatenate(all_patches, axis=0)
        
        if callback: callback(f"Memory Bank: {training_features.shape[0]} patches. Subsampling...", 80)
        
        # Step 3: Manage Memory
        # If we have too many memories, pick 100,000 random ones.
        n_samples = training_features.shape[0]
        sample_size = min(n_samples, 100000) 
        indices = np.random.choice(n_samples, sample_size, replace=False)
        self.memory_bank = training_features[indices]
        
        # Step 4: Build the "Search Index" so we can find nearest neighbors fast
        if callback: callback("Building Nearest Neighbor Index...", 85)
        # algorithm='brute' is much faster for high-dimensional data (feature dim > 100)
        self.nn = NearestNeighbors(n_neighbors=3, algorithm='brute', metric='euclidean', n_jobs=1)
        self.nn.fit(self.memory_bank)
        
        # Step 5: Auto-Calibrate the Threshold
        # We check the scores of our training images to decide what "Normal" is.
        if callback: callback("Auto-Calibrating Threshold...", 90)
        max_scores = []
        for i, img in enumerate(images):
            # Update progress for user so they don't think it's stuck
            if callback: 
                prog = 90 + int(9 * (i / len(images)))
                callback(f"Calibrating on Image {i+1}/{len(images)}...", prog)
                
            heatmap = self._calculate_score(img)
            max_scores.append(np.max(heatmap))
        
        if max_scores:
            mu = np.mean(max_scores) # Average score
            sigma = np.std(max_scores) # Standard Deviation (swing)
            
            # Set threshold to Average + 3x Swing (covers 99.7% of normal)
            self.threshold = mu + 3 * sigma
            
            # Safety check: Threshold must be at least a tiny bit higher than the max training score
            if self.threshold < np.max(max_scores):
                 self.threshold = np.max(max_scores) * 1.01
        else:
            self.threshold = 5.0 # Fallback default
        
        if callback: callback("Training Complete", 100)
        
        return {
            "status": "success", 
            "images_processed": count, 
            "model_type": "WideResNet101+HyperAugment",
            "threshold": float(self.threshold)
        }

    def predict(self, image_path):
        """
        The Inference Function.
        Takes a new image and checks if it has anomalies.
        """
        # Ensure we are trained
        if self.memory_bank is None:
            raise Exception("Model not trained")
            
        img = cv2.imread(image_path)
        if img is None: raise Exception("Cannot read image")
        
        # Optional Warning
        if not image_quality_ok(img):
            print("Warning: Input image is blurry")
        
        # Step 1: Calculate the anomaly heatmap
        heatmap = self._calculate_score(img)
        
        # Step 2: Find the highest anomaly score in the image
        max_score = np.max(heatmap)
        
        # Step 3: Decide if it is a defect (Is score > threshold?)
        is_anomaly = max_score > self.threshold
        
        # Step 4: Draw Visualization
        # Resize heatmap to match original image size
        heatmap_full = cv2.resize(heatmap, (img.shape[1], img.shape[0]))
        
        # Normalize heatmap colors for display
        norm_map = heatmap_full / (self.threshold * 1.2)
        norm_map = np.clip(norm_map, 0, 1)
        heatmap_uint8 = (norm_map * 255).astype(np.uint8)
        
        # Create a rainbow color overlay
        heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
        
        # Blend overlay with original image
        overlay = cv2.addWeighted(img, 0.6, heatmap_color, 0.4, 0)
        
        # If it's an anomaly, draw Red Box and Text
        if is_anomaly:
            # Create a black & white mask of where the defect is
            _, thresh = cv2.threshold(heatmap_full, self.threshold, 255, cv2.THRESH_BINARY)
            thresh = thresh.astype(np.uint8)
            
            # Find the blobs (contours) of the defect
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            scale = max(img.shape[0], img.shape[1]) / 1000.0
            if scale < 1: scale = 1
            thickness = int(3 * scale)
            font_scale = 0.8 * scale
            
            if contours:
                # Find the biggest defect blob
                c = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(c)
                
                # Draw Red Rectangle around it
                cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 0, 255), thickness)
                
                # Draw Red Arrow pointing to center
                center_x, center_y = x + w//2, y + h//2
                start_pt = (max(0,center_x-int(40*scale)), max(0,center_y-int(40*scale)))
                cv2.arrowedLine(overlay, start_pt, (center_x, center_y), (0, 0, 255), thickness, tipLength=0.3)
                
                # Write "DEFECT" text
                cv2.putText(overlay, f"DEFECT {max_score:.1f}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 255), thickness)

        # Save the result image
        heatmap_filename = "heatmap_" + os.path.basename(image_path)
        res_dir = os.path.join(os.path.dirname(image_path), "..", "static", "results")
        os.makedirs(res_dir, exist_ok=True)
        heatmap_path = os.path.join(res_dir, heatmap_filename)
        cv2.imwrite(heatmap_path, overlay)
        
        return {
            "score": float(max_score),
            "threshold": float(self.threshold),
            "is_anomaly": bool(is_anomaly),
            "heatmap_url": f"/static/results/{heatmap_filename}"
        }

    def save_model(self, path):
        """Saves what the brain learned to a file."""
        if self.memory_bank is not None:
            data = {"memory_bank": self.memory_bank, "threshold": self.threshold}
            with open(path, 'wb') as f:
                pickle.dump(data, f)
            print(f"Model saved to {path}")

    def load_model(self, path):
        """Loads a previously saved brain."""
        try:
            with open(path, 'rb') as f:
                data = pickle.load(f)
            
            if isinstance(data, dict):
                self.memory_bank = data.get("memory_bank")
                self.threshold = data.get("threshold", 5.0)
            elif isinstance(data, np.ndarray):
                self.memory_bank = data
                self.threshold = 5.0
            
            # We need to rebuild the search index after loading
            # We need to rebuild the search index after loading
            self.nn = NearestNeighbors(n_neighbors=3, algorithm='brute', metric='euclidean', n_jobs=1)
            self.nn.fit(self.memory_bank)
            print(f"Model loaded. threshold={self.threshold}")
        except Exception as e:
            print(f"Failed to load model: {e}")
            self.memory_bank = None
