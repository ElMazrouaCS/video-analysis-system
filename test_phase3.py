from app.orchestrator.orchestrator import Orchestrator
import json

VIDEO_PATH = "videos/test.mp4"

print("Initialisation...")
orchestrator = Orchestrator()

print("\nAnalyse en cours...")
report = orchestrator.analyze_video(VIDEO_PATH, skip_frames=10)

print("\n RAPPORT FINAL")
print(json.dumps(report, indent=2, default=str))

# Résumé lisible
print("\n RÉSUMÉ ")
print(f"Durée vidéo     : {report['video_info']['duration_seconds']}s")
print(f"Frames analysées: {report['motion_analysis']['total_frames_analyzed']}")
print(f"Frames avec mvt : {report['motion_analysis']['frames_with_motion']}")
print(f"YOLO skippé     : {report['motion_analysis']['routing_efficiency']}")
print(f"Personnes max   : {report['object_analysis']['max_persons_in_frame']}")
print(f"Classes trouvées: {report['object_analysis']['classes_detected']}")
print(f"Niveau de risque: {report['risk_assessment']['risk_level']}")
print(f"Temps traitement: {report['performance']['processing_time_seconds']}s") 
