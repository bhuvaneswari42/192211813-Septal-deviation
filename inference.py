import io
import numpy as np
import cv2
import base64
import hashlib
from ultralytics import YOLO
from PIL import Image

class InferenceEngine:
    def __init__(self, model_path_pt=None):
        self.model_path = model_path_pt
        self.model = None
        
        print("🔧 Initializing Inference Engine...")
        self.load_model()

    def load_model(self):
        """
        Load the YOLOv8 model.
        """
        if self.model_path:
            print(f"📂 Loading YOLO model from {self.model_path}")
            try:
                self.model = YOLO(self.model_path)
                print("✅ YOLO model loaded successfully.")
                # Print available class names
                if hasattr(self.model, 'names'):
                    print(f"📋 Model classes: {self.model.names}")
                else:
                    print("⚠️  Model loaded but class names not available")
            except Exception as e:
                print(f"❌ Failed to load YOLO model: {e}")
                import traceback
                traceback.print_exc()
                self.model = None
        else:
             print("⚠️  No model path provided.")

    def predict(self, image_bytes):
        """
        Run inference on the image bytes.
        Returns a dict with condition, confidence, bounding_box, and annotated_image_bytes.
        """
        # Calculate image hash for debugging
        image_hash = hashlib.md5(image_bytes).hexdigest()[:8]
        print(f"\n{'='*60}")
        print(f"🔍 Starting inference for image (hash: {image_hash})")
        print(f"📊 Image size: {len(image_bytes)} bytes")
        
        if not self.model:
            print("⚠️  Model not loaded, returning mock output")
            return self._mock_output()

        try:
            # Convert bytes to numpy array for OpenCV
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                raise ValueError("Could not decode image")
            
            print(f"📐 Decoded image shape: {img.shape}")
            print(f"📊 Image stats: mean={img.mean():.2f}, std={img.std():.2f}, min={img.min()}, max={img.max()}")

            # Run inference with lowered confidence threshold (0.15 instead of 0.35)
            print(f"🤖 Running YOLO inference with confidence threshold: 0.15")
            results = self.model(img, verbose=False, conf=0.15, iou=0.45)[0]
            
            print(f"📦 Detection results: {len(results.boxes)} boxes found above threshold")
            
            # Also run with very low threshold to see ALL possible detections
            results_all = self.model(img, verbose=False, conf=0.01, iou=0.45)[0]
            if len(results_all.boxes) > len(results.boxes):
                print(f"📊 Additional low-confidence detections (below 0.15 threshold): {len(results_all.boxes) - len(results.boxes)}")
                for idx, box in enumerate(results_all.boxes):
                    conf = float(box.conf[0].item())
                    if conf < 0.15:  # Only show below-threshold detections
                        cls_id = int(box.cls[0].item())
                        class_name = results_all.names[cls_id]
                        print(f"  Low-conf detection: class={class_name}, confidence={conf:.4f}")
            
            detected_condition = "Normal"
            max_conf = 0.0
            bbox = [0, 0, 0, 0]

            if len(results.boxes) > 0:
                # Log all detections above threshold
                print(f"🎯 Detections above 0.15 threshold:")
                for idx, box in enumerate(results.boxes):
                    cls_id = int(box.cls[0].item())
                    conf = float(box.conf[0].item())
                    class_name = results.names[cls_id]
                    coords = box.xyxy[0].tolist()
                    print(f"  Box {idx}: class={class_name}, confidence={conf:.4f}, bbox={coords}")
                
                # Get the highest confidence detection
                box = results.boxes[0]
                cls_id = int(box.cls[0].item())
                detected_condition = results.names[cls_id]
                max_conf = float(box.conf[0].item())
                bbox = box.xyxy[0].tolist() # [x1, y1, x2, y2]
                
                print(f"✅ Selected detection: {detected_condition} (confidence: {max_conf:.4f})")
            else:
                print(f"ℹ️  No detections above 0.15 threshold, classifying as Normal")
            
            # Draw annotations
            annotated_img = results.plot() # Ultralytics has a built-in plot method
            
            # If normal, add text overlay
            if len(results.boxes) == 0:
                h, w = img.shape[:2]
                cv2.putText(annotated_img, "NORMAL - No Abnormalities Detected", 
                           (int(w*0.1), int(h*0.5)), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                max_conf = 1.0 # High confidence it's normal

            # Encode annotated image back to bytes
            _, buffer = cv2.imencode('.jpg', annotated_img)
            annotated_bytes = buffer.tobytes()
            
            result = {
                "condition": detected_condition,
                "confidence": max_conf,
                "bounding_box": bbox,
                "annotated_image": annotated_bytes
            }
            
            print(f"🎯 Final Result: {detected_condition} (confidence: {max_conf:.2%})")
            print(f"{'='*60}\n")
            
            return result

        except Exception as e:
            print(f"❌ Inference failed: {e}")
            import traceback
            traceback.print_exc()
            return self._mock_output()

    def _mock_output(self):
        # Fallback if model fails or not loaded
        print("⚠️  Returning mock output due to error")
        return {
            "condition": "Error/Unknown",
            "confidence": 0.0,
            "bounding_box": [0,0,0,0],
            "annotated_image": None 
        }

# Singleton instance
engine = InferenceEngine(
    model_path_pt="models/global_model.pt" 
)

