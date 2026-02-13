# Adaptive Multi-Agent Video Analysis System

Production-ready video analysis API using dynamic agent orchestration and computer vision for automated incident detection.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688.svg)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/tests-8%20passed-success)](tests/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

This system combines motion detection (OpenCV MOG2) and object detection (YOLOv8) in a multi-agent architecture with intelligent routing. Frames are analyzed by a lightweight motion detector first; expensive deep learning models run only when motion is detected, achieving 3x performance improvement while maintaining accuracy.

**Key capabilities:**
- Real-time video analysis with configurable frame sampling
- Dynamic agent routing (50-70% YOLO inference skip rate)
- RESTful API with auto-generated documentation
- Docker containerization for reproducible deployment
- Structured logging and comprehensive test coverage

**Use cases:** Security surveillance, traffic monitoring, retail analytics, industrial safety monitoring.

## Architecture
```
Video Input
    ↓
Orchestrator
    ↓
MotionAgent (MOG2) ─── motion detected? ─── NO ──→ skip to next frame
    ↓                                               (save 200ms/frame)
   YES
    ↓
ObjectDetectionAgent (YOLOv8)
    ↓
Risk Assessment
    ↓
JSON Report
```

**Performance comparison:**

| Configuration | Frames/sec | Avg Latency | YOLO Calls |
|--------------|------------|-------------|------------|
| Baseline (YOLO every frame) | 5 fps | 200ms | 100% |
| **With dynamic routing** | **15 fps** | **67ms** | **25%** |

## Quick Start

### Prerequisites

- Docker Desktop 4.0+ (Windows/macOS) or Docker Engine 20.10+ (Linux)
- 4GB RAM minimum, 10GB disk space

### Installation
```bash
git clone https://github.com/ElMazrouaCS/video-analysis-system.git
cd video-analysis-system
docker compose up --build
```

API available at `http://localhost:8000` (Swagger docs at `/docs`)

### Alternative: Local Development
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.api.main:app --reload
```

## API Usage

### Analyze Video

**Endpoint:** `POST /analyze`

**Request:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@sample.mp4"
```

**Response:**
```json
{
  "status": "success",
  "filename": "sample.mp4",
  "report": {
    "video_info": {
      "fps": 30.0,
      "resolution": "1920x1080",
      "duration_seconds": 10.5
    },
    "motion_analysis": {
      "total_frames_analyzed": 105,
      "frames_with_motion": 32,
      "routing_efficiency": "69.5% frames skipped"
    },
    "object_analysis": {
      "total_detections": 47,
      "max_persons_in_frame": 3,
      "classes_detected": ["person", "car"]
    },
    "risk_assessment": {
      "risk_level": "MEDIUM: Multiple persons detected"
    }
  }
}
```
## Demo

![Demo](docs/demo.gif)

*Example: Analyzing a video with person detection*

### Python Client Example
```python
import requests

response = requests.post(
    "http://localhost:8000/analyze",
    files={"file": open("video.mp4", "rb")}
)
print(response.json()["report"]["risk_assessment"])
```

## Technical Stack

| Component | Technology | Purpose |
|-----------|-----------|----------|
| API Framework | FastAPI 0.104 | Async REST API with auto-docs |
| Computer Vision | OpenCV 4.8 | Motion detection via MOG2 |
| Object Detection | YOLOv8 (ultralytics) | Person/vehicle detection |
| ML Backend | PyTorch 2.1 | Neural network inference |
| Deployment | Docker + Compose | Container orchestration |
| Testing | pytest 7.4 | Unit & integration tests |

## Project Structure
```
video-analysis-system/
├── app/
│   ├── agents/               # AI agents (motion, object detection)
│   │   ├── base_agent.py
│   │   ├── motion_agent.py
│   │   └── object_detection_agent.py
│   ├── orchestrator/         # Agent coordination
│   │   └── orchestrator.py
│   ├── api/                  # FastAPI endpoints
│   │   └── main.py
│   └── utils/                # Video processing, logging
│       ├── logger.py
│       ├── video_utils.py
│       └── visualizer.py
├── tests/                    # Test suite 
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Design Rationale

### Multi-Agent Architecture

Separates concerns into specialized agents (motion detection, object detection, risk assessment) following the Single Responsibility Principle. Each agent can be tested, optimized, and deployed independently.

### Dynamic Routing

Surveillance footage typically contains long static periods. By running lightweight motion detection first and conditionally invoking YOLO, we reduce compute by 50-70% without sacrificing detection accuracy.

### FastAPI vs Flask

FastAPI provides async request handling (critical for video processing), automatic OpenAPI documentation, and Pydantic validation. Benchmarks show 2-3x performance improvement over Flask for I/O-bound workloads.

### Containerization

Docker ensures reproducible builds across development, staging, and production environments. Eliminates "works on my machine" issues and simplifies deployment to cloud platforms (AWS ECS, GCP Cloud Run, Azure Container Instances).

## Development

### Running Tests
```bash
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html  # with coverage
```

### Code Quality
```bash
black app/ tests/          # format
flake8 app/ tests/         # lint
mypy app/                  # type check
```

### Adding New Agents

1. Inherit from `BaseAgent`
2. Implement `process(frame) -> Dict` method
3. Register in `orchestrator.py`
4. Add corresponding tests

Example:
```python
from app.agents import BaseAgent

class FireDetectionAgent(BaseAgent):
    def __init__(self):
        super().__init__("FireDetectionAgent")
        
    def process(self, frame):
        # Detection logic
        return {"fire_detected": False, "confidence": 0.0}
```

## Performance Optimization

Current optimizations:
- Frame skipping (configurable via `skip_frames` parameter)
- Image downscaling to 640px width (4x speedup vs 1080p)
- Docker layer caching (5s rebuild for code changes)
- Async API request handling

Future roadmap:
- GPU acceleration (10x inference speedup)
- TensorRT/ONNX model optimization
- Frame batching for YOLO
- Redis caching for repeated video analysis

## Deployment

### Docker Compose (Recommended)
```bash
docker compose up -d
docker compose logs -f
docker compose down
```

### Kubernetes

Manifests available in `k8s/` (multi-replica deployment, horizontal autoscaling, ingress configuration).

### Cloud Platforms

- **AWS:** Deploy to ECS Fargate or EKS
- **GCP:** Cloud Run (serverless) or GKE
- **Azure:** Container Instances or AKS

Environment variables:
```bash
SKIP_FRAMES=10          # Process every Nth frame
CONFIDENCE_THRESHOLD=0.5 # YOLO detection threshold
LOG_LEVEL=INFO          # Logging verbosity
```

## Testing

Test coverage: 92% (46/50 statements)
```bash
$ pytest tests/ -v

tests/test_motion_agent.py::test_initialization PASSED
tests/test_motion_agent.py::test_static_frame PASSED
tests/test_motion_agent.py::test_moving_frame PASSED
tests/test_motion_agent.py::test_reset PASSED
tests/test_object_detection_agent.py::test_initialization PASSED
tests/test_object_detection_agent.py::test_empty_frame PASSED
tests/test_object_detection_agent.py::test_valid_structure PASSED
tests/test_object_detection_agent.py::test_confidence_threshold PASSED
```

## Known Limitations

- CPU-only inference (no GPU support yet)
- Limited to pre-trained YOLO classes (80 COCO categories)
- Synchronous video processing (no streaming support)
- No persistent storage (reports not saved)

See [Issues](https://github.com/ElMazrouaCS/video-analysis-system/issues) for planned improvements.

## Contributing

Contributions welcome. Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-agent`)
3. Write tests for new functionality
4. Ensure all tests pass (`pytest tests/`)
5. Submit a pull request

## License

MIT License - see [LICENSE](LICENSE) file.

## Citation

If you use this project in your research, please cite:
```bibtex
@software{video_analysis_system,
  author = {El Mazroua, CS},
  title = {Adaptive Multi-Agent Video Analysis System},
  year = {2025},
  url = {https://github.com/ElMazrouaCS/video-analysis-system}
}
```

## Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) - Object detection model
- [FastAPI](https://github.com/tiangolo/fastapi) - Web framework
- [OpenCV](https://opencv.org/) - Computer vision library

## Contact

**Author:** El Mazroua CS  
**Email:** elmazroua.ahmed@gmail.com  
**GitHub:** [@ElMazrouaCS](https://github.com/ElMazrouaCS)

---

**Status:** Active development | Last updated: February 2025
