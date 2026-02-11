from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import shutil
from pathlib import Path
from app.orchestrator.orchestrator import Orchestrator

app = FastAPI(
    title="Video Analysis System",
    version="2.0.0",
    description="""
    Multi-agent video analysis system.

    ## Features
    - Motion Detection (Background Subtraction MOG2)
    - Object Detection (YOLOv8)
    - Dynamic Routing (skip YOLO when no motion)
    - Risk Assessment
    """
)

# Global orchestrator instance.
# Agents and models are loaded once at startup
# and reused across requests.
orchestrator = Orchestrator()

# Supported video formats
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}


@app.get("/")
def root():
    """
    Basic service metadata endpoint.
    Useful for quick checks and documentation previews.
    """
    return {
        "message": "Video Analysis System",
        "version": "2.0.0",
        "agents": ["MotionAgent", "ObjectDetectionAgent"],
        "status": "running"
    }


@app.get("/health")
def health():
    """
    Health check endpoint.

    Intended for monitoring systems,
    container orchestration, or load balancers.
    """
    return {
        "status": "healthy",
        "orchestrator": "ready",
        "agents": ["MotionAgent (MOG2)", "ObjectDetectionAgent (YOLOv8n)"]
    }


@app.post("/analyze")
async def analyze_video(file: UploadFile = File(...)):
    """
    Analyze an uploaded video and return a structured report.

    Steps:
        - Validate file format
        - Store file temporarily
        - Run full analysis pipeline
        - Return JSON report
    """

    # Validate file extension 
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format: {file_ext}. "
                   f"Allowed formats: {list(ALLOWED_EXTENSIONS)}"
        )

    # Save uploaded file 
    video_path = Path("videos") / file.filename
    video_path.parent.mkdir(exist_ok=True)

    try:
        with video_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"File saving failed: {str(e)}"
        )

    # Run analysis pipeline
    try:
        result = orchestrator.analyze_video(
            str(video_path),
            skip_frames=10
        )
    except Exception as e:
        # Clean up file if analysis fails
        video_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

    return JSONResponse({
        "status": "success",
        "filename": file.filename,
        "report": result
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
