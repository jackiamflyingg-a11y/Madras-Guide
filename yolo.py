import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO("yolov8n.pt")  # load globally
relevant_objects = {"clock", "person", "building", "bench", "car", "bus", "boat"}

def yolo_detect(image_bytes):
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    results = model(img, device="cpu")
    detected_objects = []

    for r in results:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            confidence = float(box.conf[0])
            label = model.names[cls_id]
            if confidence > 0.4 and label in relevant_objects:
                # Only return label and bounding box, not crop for CLIP
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                detected_objects.append({
                    "label": label,
                    "bbox": (x1, y1, x2, y2),
                    "confidence": confidence
                })
    return detected_objects