from app.orchestrator.orchestrator import Orchestrator
import json

VIDEO_PATH = "videos/test.mp4"

# Initialize
orchestrator = Orchestrator()

# Analyse
print("Analyzing video...")
report = orchestrator.analyze_video(VIDEO_PATH, skip_frames=10)

# Displays the formatted report
print("\ FINAL REPORT ")
print(json.dumps(report, indent=2))