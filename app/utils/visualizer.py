import cv2
import numpy as np
from typing import List, Dict


# CLASS COLORS (BGR format for OpenCV)
COLORS = {
    "person":     (0, 255, 0),
    "car":        (255, 0, 0),
    "truck":      (0, 0, 255),
    "bicycle":    (255, 255, 0),
    "motorcycle": (255, 0, 255),
    "bus":        (0, 165, 255),
    "default":    (200, 200, 200)
}


def draw_detections(frame: np.ndarray,
                    detections: List[Dict],
                    motion_result: Dict = None) -> np.ndarray:
    """
    Render detection results on a video frame.

    Args:
        frame: Input frame in BGR format.
        detections: List of object detections (YOLO output).
        motion_result: Optional motion detection output.

    Returns:
        Annotated frame with bounding boxes and overlays.
    """

    # Work on a copy to preserve the original frame
    annotated = frame.copy()

    # Draw object bounding boxes
    for det in detections:
        bbox       = det["bbox"]
        class_name = det["class"]
        confidence = det["confidence"]

        x1 = bbox["x1"]
        y1 = bbox["y1"]
        x2 = bbox["x2"]
        y2 = bbox["y2"]

        # Select color based on detected class
        color = COLORS.get(class_name, COLORS["default"])

        # Bounding box
        cv2.rectangle(
            annotated,
            (x1, y1), (x2, y2),
            color,
            thickness=2
        )

        # Label text
        label = f"{class_name} {confidence:.0%}"

        # Compute text size for background rendering
        (text_w, text_h), _ = cv2.getTextSize(
            label,
            cv2.FONT_HERSHEY_SIMPLEX,
            fontScale=0.6,
            thickness=1
        )

        # Label background
        cv2.rectangle(
            annotated,
            (x1, y1 - text_h - 8),
            (x1 + text_w + 4, y1),
            color,
            thickness=-1
        )

        # Label text
        cv2.putText(
            annotated,
            label,
            (x1 + 2, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            fontScale=0.6,
            color=(0, 0, 0),
            thickness=1
        )

    # Motion status overlay
    if motion_result:
        motion_pct = motion_result["motion_percentage"]
        detected   = motion_result["motion_detected"]

        status_color = (0, 0, 255) if detected else (0, 255, 0)
        status_text  = f"Motion: {motion_pct:.1f}%"

        cv2.putText(
            annotated,
            status_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            fontScale=0.8,
            color=status_color,
            thickness=2
        )

    return annotated


def create_demo_video(video_path: str,
                      output_path: str,
                      orchestrator) -> None:
    """
    Generate an annotated demo video using the full analysis pipeline.

    Workflow:
        - Read input video
        - Process each frame
        - Apply motion + object detection
        - Render overlays
        - Export annotated output video
    """

    from app.utils.video_utils import resize_frame
    import cv2

    # Extract video metadata
    cap    = cv2.VideoCapture(video_path)
    fps    = cap.get(cv2.CAP_PROP_FPS)
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    # Output video writer (MP4 codec)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (640, 360))

    from app.utils.video_utils import extract_frames

    # Process frames sequentially
    for frame in extract_frames(video_path, skip_frames=1):
        frame = resize_frame(frame, width=640)

        motion = orchestrator.motion_agent.process(frame)

        detections = []
        if motion["motion_detected"]:
            objects    = orchestrator.object_agent.process(frame)
            detections = objects["detections"]

        annotated = draw_detections(frame, detections, motion)
        out.write(annotated)

    out.release()
    print(f"Demo video saved to: {output_path}")
 
