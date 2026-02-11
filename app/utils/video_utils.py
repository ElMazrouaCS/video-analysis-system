import cv2
import numpy as np
from typing import Generator


def extract_frames(video_path: str, skip_frames: int = 5) -> Generator:
    """
    Efficiently extract frames from a video stream.

    Frames are yielded incrementally to reduce memory usage.
    """
    
    # Open video stream
    cap = cv2.VideoCapture(video_path)
    
    frame_count = 0
    
    # Read video frame by frame
    while cap.isOpened():
        ret, frame = cap.read()
        
        if not ret:
            break
        
        # Yield one frame every `skip_frames`
        if frame_count % skip_frames == 0:
            yield frame
        
        frame_count += 1
    
    # Release video resource
    cap.release()


def resize_frame(frame: np.ndarray, width: int = 640) -> np.ndarray:
    """
    Resize a frame while preserving aspect ratio.
    """
    
    # Compute new height to preserve aspect ratio
    height = int(frame.shape[0] * (width / frame.shape[1]))
    
    # Resize using OpenCV
    return cv2.resize(frame, (width, height))


def get_video_info(video_path: str) -> dict:
    """
    Retrieve basic metadata from a video file.
    """
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return {"error": "Cannot open video file"}
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    duration = frame_count / fps if fps > 0 else 0
    
    cap.release()
    
    return {
        "fps": round(fps, 2),
        "resolution": f"{width}x{height}",
        "total_frames": frame_count,
        "duration_seconds": round(duration, 2)
    }