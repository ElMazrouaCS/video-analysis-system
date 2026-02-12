"""
Video Analysis System

A production-ready multi-agent video analysis system using dynamic routing for efficient incident detection.

Architecture:
    - Motion Detection Agent (Background Subtraction MOG2)
    - Object Detection Agent (YOLOv8)
    - Dynamic Orchestrator (routes frames intelligently)
    - REST API (FastAPI)

Usage:
    >>> from app.orchestrator import Orchestrator
    >>> orchestrator = Orchestrator()
    >>> report = orchestrator.analyze_video("video.mp4")

Author: El Mazroua CS
Version: 2.0.0
"""

__version__ = "2.0.0"
__author__ = "El Mazroua CS"
__license__ = "MIT"

# Package metadata
__all__ = [
    "agents",
    "orchestrator",
    "api",
    "utils",
] 
