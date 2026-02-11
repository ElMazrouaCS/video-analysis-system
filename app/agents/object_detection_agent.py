import numpy as np
from ultralytics import YOLO  # YOLO object detection framework
from app.agents.base_agent import BaseAgent
from typing import Dict, Any, List


class ObjectDetectionAgent(BaseAgent):
    """
    YOLOv8-based object detection agent.

    Role in the pipeline:
        Receives a frame → performs object detection →
        returns structured detection results (classes + positions).

    Why YOLOv8:
        - State-of-the-art object detection
        - Pretrained models available (no training required)
        - Simple inference API
        - Efficient even on CPU (nano version)
    """

    # Subset of COCO classes relevant for surveillance use cases
    TARGET_CLASSES = {
        "person",
        "bicycle",
        "car",
        "motorcycle",
        "bus",
        "truck"
    }

    def __init__(self,
                 model_size: str = "yolov8n.pt",
                 confidence_threshold: float = 0.5):
        """
        Initialize the detection agent with a YOLO model.

        Args:
            model_size (str): YOLO model variant (nano, small, medium, etc.)
            confidence_threshold (float): Minimum confidence required
                                          for a detection to be accepted.
        """
        super().__init__("ObjectDetectionAgent")

        self.confidence_threshold = confidence_threshold

        # MODEL LOADING
        self.logger.info(f"Loading YOLO model: {model_size}")

        # Loads pretrained model (auto-download if not available locally)
        self.model = YOLO(model_size)

        self.logger.info("YOLO model loaded successfully")

    def process(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Run object detection on a single frame.

        Args:
            frame (np.ndarray): BGR image with shape (H, W, 3)

        Returns:
            dict:
                {
                    "total_objects": int,
                    "detections": list,
                    "has_persons": bool,
                    "person_count": int,
                    "classes_found": list
                }

        Processing pipeline:
            Frame → YOLO inference → class & confidence filtering →
            bounding box processing → structured output
        """

        # 1. YOLO INFERENCE 
        results = self.model(
            frame,
            verbose=False  # Disable YOLO console output
        )

        # Single-image inference (take first result)
        raw_result = results[0]

        # 2. DETECTION EXTRACTION 
        detections = []

        for box in raw_result.boxes:

            # Extract class information
            class_id = int(box.cls[0])
            class_name = raw_result.names[class_id]

            # Extract confidence score
            confidence = float(box.conf[0])

            # Filtering 

            # Confidence threshold filter
            if confidence < self.confidence_threshold:
                continue

            # Target class filter
            if class_name not in self.TARGET_CLASSES:
                continue

            # Bounding box processing
            bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]

            x1, y1, x2, y2 = [int(coord) for coord in bbox]

            # Compute geometric features
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)

            width = x2 - x1
            height = y2 - y1
            area = width * height

            detections.append({
                "class": class_name,
                "confidence": round(confidence, 3),
                "bbox": {
                    "x1": x1, "y1": y1,
                    "x2": x2, "y2": y2
                },
                "center": {"x": center_x, "y": center_y},
                "size": {
                    "width": width,
                    "height": height,
                    "area": area
                }
            })

        # 3. AGGREGATED METRICS
        person_count = sum(
            1 for d in detections if d["class"] == "person"
        )

        # Unique detected classes
        classes_found = list({d["class"] for d in detections})

        # 4. FINAL STRUCTURED OUTPUT
        result = {
            "total_objects": int(len(detections)),
            "detections": detections,
            "has_persons": bool(person_count > 0),
            "person_count": int(person_count),
            "classes_found": classes_found
        }

        # Log concise summary (avoid logging full detection payload)
        self.log_result({
            "total_objects": result["total_objects"],
            "person_count": result["person_count"],
            "classes": classes_found
        })

        return result 
