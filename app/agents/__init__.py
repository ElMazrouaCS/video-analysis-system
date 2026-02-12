"""
Agents Package

Specialized AI agents for video analysis with a common interface.

Available Agents:
    - BaseAgent: Abstract base class defining the agent interface
    - MotionAgent: Detects movement using Background Subtraction (MOG2)
    - ObjectDetectionAgent: Detects objects/persons using YOLOv8

Design Pattern:
    Template Method - All agents implement the `process()` method

"""

from .base_agent import BaseAgent
from .motion_agent import MotionAgent
from .object_detection_agent import ObjectDetectionAgent

__all__ = [
    "BaseAgent",
    "MotionAgent",
    "ObjectDetectionAgent",
]

# Agent registry for dynamic loading (future enhancement)
AVAILABLE_AGENTS = {
    "motion": MotionAgent,
    "object_detection": ObjectDetectionAgent,
} 
