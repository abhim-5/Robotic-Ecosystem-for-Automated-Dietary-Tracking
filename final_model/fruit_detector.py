import json
import os
from ultralytics import YOLO

class NutritionalFruitDetector:
    def __init__(self, model_folder_path):
        # We look for the exported NCNN folder created by your training script
        self.model = YOLO(model_folder_path, task='detect')

    def analyze_fruit(self, image_path):
        """
        Processes an image from the Pi camera and returns JSON result.
        """
        # Run inference (conf=0.5 filters out low-confidence background noise)
        results = self.model(image_path, conf=0.5, verbose=False)
        
        # Check if fruit was detected
        if len(results[0].boxes) > 0:
            # Get the top detection
            best_box = results[0].boxes[0]
            class_id = int(best_box.cls)
            confidence = float(best_box.conf)
            food_name = self.model.names[class_id]
            
            return json.dumps({
                "food_name": food_name.lower(),
                "confidence": round(confidence, 2)
            }, indent=2)
        else:
            return json.dumps({"error": "No fruit detected"}, indent=2)

# This block allows your friend to test the script easily
if __name__ == "__main__":
    # Point this to the folder your training script just created
    model_path = 'runs/detect/train/weights/best_ncnn_model'
    detector = NutritionalFruitDetector(model_path)
    
    # Simple test (replace with actual camera path)
    # print(detector.analyze_fruit("test_image.jpg"))