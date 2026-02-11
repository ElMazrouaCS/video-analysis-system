from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import shutil
from pathlib import Path

# ORCHESTRATOR IMPORT 
from app.orchestrator.orchestrator import Orchestrator


# APPLICATION SETUP 
app = FastAPI(
    title="Video Analysis System",
    version="1.0.0",
    description="Multi-agent video analysis API with motion detection"
)

# Global orchestrator instance (initialized at startup)
orchestrator = Orchestrator()


# API ENDPOINTS
@app.get("/")
def root():
    """Basic health check endpoint."""
    return {
        "message": "Video Analysis System API",
        "status": "running",
        "version": "1.0.0"
    }


@app.post("/analyze")
async def analyze_video(file: UploadFile = File(...)):
    """
    Upload and analyze a video file.

    Pipeline:
        - File validation
        - Temporary storage
        - Video analysis
        - JSON report generation
    """
    
    # File validation
    allowed_extensions = [".mp4", ".avi", ".mov", ".mkv"]
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {allowed_extensions}"
        )
    
    # Temporary storage
    video_path = Path(f"videos/{file.filename}")
    video_path.parent.mkdir(exist_ok=True)
    
    try:
        with video_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )
    
    # Video analysis
    try:
        result = orchestrator.analyze_video(
            str(video_path),
            skip_frames=10
        )
    except Exception as e:
        # Cleanup on failure
        video_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )
    
    # API response 
    return JSONResponse({
        "status": "success",
        "filename": file.filename,
        "analysis": result
    })


@app.get("/health")
def health():
    """
    Detailed service health endpoint.

    Useful for monitoring, CI/CD and container orchestration.
    """
    return {
        "status": "healthy",
        "orchestrator": "ready",
        "agents": ["MotionAgent"]
    }


# APPLICATION ENTRY POINT
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
