 
"""
API Package

FastAPI REST interface for video analysis system.

Endpoints:
    GET  /           - Health check
    GET  /health     - Detailed health status
    POST /analyze    - Analyze uploaded video file

Features:
    - Auto-generated Swagger documentation (/docs)
    - Auto-generated ReDoc documentation (/redoc)
    - File upload validation
    - Structured error handling
    - JSON response formatting

Example Request:
    curl -X POST "http://localhost:8000/analyze" \\
      -H "Content-Type: multipart/form-data" \\
      -F "file=@video.mp4"

Example Response:
    {
      "status": "success",
      "filename": "video.mp4",
      "report": {
        "motion_analysis": {...},
        "object_analysis": {...},
        "risk_assessment": {...}
      }
    }
"""

from .main import app

__all__ = ["app"]

# API version (can differ from package version)
API_VERSION = "v1"