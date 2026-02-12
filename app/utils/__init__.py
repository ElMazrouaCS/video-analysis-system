"""
Utils Package

Utility functions for video processing, logging, and visualization.

Modules:
    - logger: Structured logging with timestamps
    - video_utils: Frame extraction, resizing, metadata
    - visualizer: Annotation and bounding box drawing

"""

from .logger import setup_logger
from .video_utils import (
    extract_frames,
    resize_frame,
    get_video_info,
)

# Import visualizer only if needed (optional dependency)
try:
    from .visualizer import draw_detections, create_demo_video
    
    __all__ = [
        "setup_logger",
        "extract_frames",
        "resize_frame",
        "get_video_info",
        "draw_detections",
        "create_demo_video",
    ]
except ImportError:
    # Visualizer not available (missing dependencies)
    __all__ = [
        "setup_logger",
        "extract_frames",
        "resize_frame",
        "get_video_info",
    ] 
