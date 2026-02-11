import cv2
import numpy as np
from app.agents.base_agent import BaseAgent
from typing import Dict, Any


class MotionAgent(BaseAgent):
    """
    Motion detection agent based on background subtraction.

    Algorithm: MOG2 (Mixture of Gaussians)
    Lightweight, stateful and suitable for real-time pipelines.
    """
    
    def __init__(
        self,
        history: int = 500,
        var_threshold: int = 16,
        detect_shadows: bool = True
    ):
        """
        Initialize the motion detection agent.
        """
        super().__init__("MotionAgent")
        
        # Background subtraction model (stateful across frames)
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=history,
            varThreshold=var_threshold,
            detectShadows=detect_shadows
        )
        
        self.logger.info(f"MotionAgent initialized with history={history}")
    
    
    def process(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Detect motion within a single video frame.
        """
        
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # Compute motion ratio
        motion_pixels = np.sum(fg_mask > 0)
        total_pixels = fg_mask.shape[0] * fg_mask.shape[1]
        motion_percentage = (motion_pixels / total_pixels) * 100
        
        # Binary motion decision
        THRESHOLD = 2.0
        motion_detected = motion_percentage > THRESHOLD
        
        # Confidence score (normalized)
        confidence = min(motion_percentage / 10, 1.0)
        
        result = {
            "motion_detected": bool(motion_percentage > THRESHOLD),
            "motion_percentage": float(round(motion_percentage, 2)),
            "confidence": float(round(min(motion_percentage / 10, 1.0), 3))
        }
        
        # Standardized agent logging
        self.log_result(result)
        
        return result
    
    
    def reset(self):
        """
        Reset the background model.
        """
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500,
            varThreshold=16,
            detectShadows=True
        )
        self.logger.info("Background model reset")
