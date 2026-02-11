 
from app.agents.motion_agent import MotionAgent
from app.utils.video_utils import extract_frames, resize_frame, get_video_info
from app.utils.logger import setup_logger
from typing import Dict
import time


class Orchestrator:
    """
    High-level coordinator for video analysis.

    Pattern: Facade
    Orchestrates multiple agents into a unified analysis pipeline.
    """
    
    def __init__(self):
        """
        Initialize orchestrator and registered agents.
        """
        self.logger = setup_logger("Orchestrator")
        
        # Registered agents
        self.motion_agent = MotionAgent()
        self.logger.info("Orchestrator initialized")
    
    
    def analyze_video(self, video_path: str, skip_frames: int = 10) -> Dict:
        """
        End-to-end video analysis pipeline.
        """
        
        self.logger.info(f"Starting analysis of: {video_path}")
        start_time = time.time()
        
        # Phase 1: Validation & metadata 
        video_info = get_video_info(video_path)
        if "error" in video_info:
            self.logger.error(f"Invalid video: {video_info['error']}")
            return {"error": video_info["error"]}
        
        self.logger.info(f"Video info: {video_info}")
        
        # Phase 2: Frame processing
        motion_results = []
        frame_count = 0
        
        for frame in extract_frames(video_path, skip_frames=skip_frames):
            frame = resize_frame(frame, width=640)
            
            motion_result = self.motion_agent.process(frame)
            motion_results.append(motion_result)
            
            frame_count += 1
            
            # Progress logging
            if frame_count % 50 == 0:
                self.logger.info(f"Processed {frame_count} frames...")
        
        # Phase 3: Aggregation
        frames_with_motion = sum(
            1 for r in motion_results if r["motion_detected"]
        )
        
        avg_motion = sum(
            r["motion_percentage"] for r in motion_results
        ) / len(motion_results)
        
        max_motion = max(
            r["motion_percentage"] for r in motion_results
        )
        
        # Phase 4: Global assessment 
        activity_ratio = frames_with_motion / frame_count
        has_significant_activity = activity_ratio > 0.3
        
        # Phase 5: Reporting 
        elapsed_time = time.time() - start_time
        
        final_report = {
            "video_info": video_info,
            "analysis": {
                "total_frames_analyzed": frame_count,
                "frames_with_motion": frames_with_motion,
                "activity_ratio": round(activity_ratio, 3),
                "average_motion_percentage": round(avg_motion, 2),
                "max_motion_percentage": round(max_motion, 2)
            },
            "assessment": {
                "has_significant_activity": has_significant_activity,
                "risk_level": self._assess_risk(activity_ratio, avg_motion)
            },
            "performance": {
                "processing_time_seconds": round(elapsed_time, 2),
                "fps": round(frame_count / elapsed_time, 2)
            }
        }
        
        self.logger.info(f"=== Analysis complete in {elapsed_time:.2f}s ===")
        self.logger.info(f"Result: {final_report['assessment']}")
        
        return final_report
    
    
    def _assess_risk(self, activity_ratio: float, avg_motion: float) -> str:
        """
        Derive a qualitative risk level from aggregated metrics.
        """
        
        if activity_ratio > 0.7 and avg_motion > 5.0:
            return "HIGH: Continuous intense activity"
        
        elif activity_ratio > 0.4 or avg_motion > 3.0:
            return "MEDIUM: Moderate activity detected"
        
        elif activity_ratio > 0.1 or avg_motion > 1.0:
            return "LOW: Minimal activity detected"
        
        else:
            return "SAFE: No significant activity"
