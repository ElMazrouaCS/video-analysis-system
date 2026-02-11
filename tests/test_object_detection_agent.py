import pytest
import numpy as np
from app.agents.object_detection_agent import ObjectDetectionAgent


def test_initialization():
    """
    Ensure the ObjectDetectionAgent initializes correctly
    and loads the YOLO model.
    """
    agent = ObjectDetectionAgent()

    assert agent.name == "ObjectDetectionAgent"
    assert agent.model is not None
    assert agent.confidence_threshold == 0.5


def test_process_empty_frame():
    """
    Validate behavior on an empty (black) frame.

    Expected:
        - No objects detected
        - Consistent output structure
        - Native Python types
    """
    agent = ObjectDetectionAgent()

    black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = agent.process(black_frame)

    # Validate output schema
    assert "total_objects" in result
    assert "detections" in result
    assert "has_persons" in result
    assert "person_count" in result
    assert "classes_found" in result

    # Validate returned data types
    assert isinstance(result["total_objects"], int)
    assert isinstance(result["has_persons"], bool)
    assert isinstance(result["person_count"], int)
    assert isinstance(result["detections"], list)

    # Black frame (no detections expected)
    assert result["total_objects"] == 0
    assert result["has_persons"] is False
    assert result["person_count"] == 0


def test_process_returns_valid_structure():
    """
    Ensure the output structure remains valid
    regardless of input content.
    """
    agent = ObjectDetectionAgent()

    # Random noise frame
    random_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    result = agent.process(random_frame)

    # Required fields must always be present
    assert "total_objects" in result
    assert "detections" in result

    # Internal consistency checks
    assert result["total_objects"] == len(result["detections"])
    assert result["person_count"] == sum(
        1 for d in result["detections"] if d["class"] == "person"
    )


def test_confidence_threshold():
    """
    Ensure detections respect the configured confidence threshold.
    """
    agent = ObjectDetectionAgent(confidence_threshold=0.9)

    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = agent.process(frame)

    # All returned detections must satisfy the threshold
    for det in result["detections"]:
        assert det["confidence"] >= 0.9
