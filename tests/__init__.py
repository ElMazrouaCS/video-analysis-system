"""
Tests Package


Unit and integration tests for the video analysis system.

Test Coverage:
    - test_motion_agent.py: Motion detection tests
    - test_object_detection_agent.py: YOLO detection tests
    - test_orchestrator.py: Orchestration logic tests

Run Tests:
    pytest tests/ -v                    # Verbose output
    pytest tests/ --cov=app             # With coverage
    pytest tests/ -k "motion"           # Only motion tests

Fixtures:
    - Sample frames (black, white, with objects)
    - Mock agents for integration tests
    - Temporary video files

"""

import sys
from pathlib import Path

# Add project root to Python path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

__all__ = []  # No public API for tests package 
