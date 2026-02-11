from app.agents.motion_agent import MotionAgent
from app.utils.video_utils import extract_frames, resize_frame
import cv2

# Path to sample video used for validation
VIDEO_PATH = "videos/test.mp4"

# Initialize motion detection agent
agent = MotionAgent()

print(" Testing Motion Agent \n")

# Process a limited number of frames
for i, frame in enumerate(extract_frames(VIDEO_PATH, skip_frames=5)):
    frame = resize_frame(frame, width=640)
    
    # Run motion analysis
    result = agent.process(frame)
    
    print(
        f"Frame {i}: Motion={result['motion_detected']}, "
        f"Percentage={result['motion_percentage']}%"
    )
    
    # Limit test duration
    if i >= 20:
        break

print("\n Motion Agent works!")
