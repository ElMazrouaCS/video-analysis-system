from app.agents.motion_agent import MotionAgent
from app.agents.object_detection_agent import ObjectDetectionAgent
from app.utils.video_utils import extract_frames, resize_frame, get_video_info
from app.utils.logger import setup_logger
from typing import Dict, List
import time


class Orchestrator:
    """
    Central coordination layer for the video analysis pipeline.

    This class acts as:
        - A Facade over multiple agents
        - A lightweight routing engine

    Strategy:
        1. Motion detection runs on every frame (cheap).
        2. Object detection (YOLO) runs only when motion is detected.

    This significantly reduces unnecessary inference cost.
    """

    def __init__(self):
        """
        Initialize orchestrator and load agents once at startup.
        Models stay in memory for the lifetime of the service.
        """
        self.logger = setup_logger("Orchestrator")
        self.logger.info("Initializing Orchestrator...")

        # Load lightweight motion detector
        self.logger.info("Loading MotionAgent...")
        self.motion_agent = MotionAgent()

        # Load heavier YOLO-based object detector
        self.logger.info("Loading ObjectDetectionAgent (YOLO)...")
        self.object_agent = ObjectDetectionAgent()

        self.logger.info("All agents loaded. Orchestrator ready.")

    def analyze_video(self,
                      video_path: str,
                      skip_frames: int = 10) -> Dict:
        """
        Full video analysis pipeline with dynamic routing.

        Flow:
            Video → Frame extraction → Motion analysis →
            Conditional object detection → Aggregation → Final report
        """

        self.logger.info(f"Starting analysis: {video_path}")
        start_time = time.time()

        # Validate video file
        video_info = get_video_info(video_path)
        if "error" in video_info:
            return {"error": video_info["error"]}

        self.logger.info(
            f"Video: {video_info['resolution']} | "
            f"{video_info['fps']}fps | "
            f"{video_info['duration_seconds']}s"
        )

        # Initialize tracking variables 
        motion_results = []
        object_results = []
        skipped_frames = 0
        frame_count = 0
        all_detections = []

        # Main processing loop
        for frame in extract_frames(video_path, skip_frames=skip_frames):

            # Resize for performance consistency
            frame = resize_frame(frame, width=640)
            frame_count += 1

            # Always run motion detection
            motion = self.motion_agent.process(frame)
            motion_results.append(motion)

            # Skip heavy detection if no motion
            if not motion["motion_detected"]:
                skipped_frames += 1
                self.logger.debug(
                    f"Frame {frame_count}: No motion, skipping YOLO"
                )
                continue

            self.logger.info(
                f"Frame {frame_count}: Motion {motion['motion_percentage']}% "
                f"→ routing to YOLO"
            )

            objects = self.object_agent.process(frame)
            object_results.append(objects)

            # Store detections with frame reference
            for det in objects["detections"]:
                all_detections.append({
                    "frame": frame_count,
                    **det
                })

            if frame_count % 20 == 0:
                self.logger.info(f"Progress: {frame_count} frames processed")

        # Aggregation phase
        elapsed_time = time.time() - start_time

        frames_with_motion = sum(
            1 for r in motion_results if r["motion_detected"]
        )

        avg_motion = float(
            sum(r["motion_percentage"] for r in motion_results)
            / max(len(motion_results), 1)
        )

        total_persons = sum(
            r["person_count"] for r in object_results
        )

        max_persons_in_frame = max(
            (r["person_count"] for r in object_results),
            default=0
        )

        all_classes = list({
            det["class"] for det in all_detections
        })

        activity_ratio = (
            frames_with_motion / max(frame_count, 1)
        )

        routing_efficiency = (
            skipped_frames / max(frame_count, 1) * 100
        )

        # Final structured report
        report = {
            "status": "success",
            "video_info": video_info,

            "motion_analysis": {
                "total_frames_analyzed": int(frame_count),
                "frames_with_motion": int(frames_with_motion),
                "frames_skipped_yolo": int(skipped_frames),
                "activity_ratio": round(activity_ratio, 3),
                "avg_motion_percentage": round(avg_motion, 2),
                "routing_efficiency": f"{routing_efficiency:.1f}% frames skipped"
            },

            "object_analysis": {
                "frames_analyzed_by_yolo": int(len(object_results)),
                "total_detections": int(len(all_detections)),
                "total_persons_detected": int(total_persons),
                "max_persons_in_frame": int(max_persons_in_frame),
                "classes_detected": all_classes,
                "all_detections": all_detections
            },

            "risk_assessment": {
                "risk_level": self._compute_risk(
                    activity_ratio,
                    max_persons_in_frame,
                    avg_motion
                ),
                "has_activity": bool(frames_with_motion > 0),
                "has_persons": bool(total_persons > 0)
            },

            "performance": {
                "processing_time_seconds": round(elapsed_time, 2),
                "frames_per_second": round(
                    frame_count / max(elapsed_time, 0.001), 1
                )
            }
        }

        self.logger.info(
            f" Analysis complete in {elapsed_time:.2f}s | "
            f"Risk: {report['risk_assessment']['risk_level']} "
        )

        return report

    def _compute_risk(self,
                      activity_ratio: float,
                      max_persons: int,
                      avg_motion: float) -> str:
        """
        Basic heuristic risk scoring based on crowd density
        and movement intensity.
        """

        if max_persons >= 5:
            return "HIGH: Crowd detected (5+ persons)"

        if max_persons >= 3 and activity_ratio > 0.5:
            return "HIGH: Multiple persons with continuous movement"

        if max_persons >= 2:
            return "MEDIUM: Multiple persons detected"

        if max_persons == 1:
            return "MEDIUM: Person detected"

        if activity_ratio > 0.5 and avg_motion > 3.0:
            return "LOW: Significant movement, no persons identified"

        if activity_ratio > 0.1:
            return "LOW: Minimal activity detected"

        return "SAFE: No significant activity"
