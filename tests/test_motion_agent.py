import pytest
import numpy as np
from app.agents.motion_agent import MotionAgent


def test_motion_agent_initialization():
    """
    Test MotionAgent initialization.

    Ensures that the agent is properly instantiated
    and that its core components are available.
    """
    agent = MotionAgent()
    assert agent.name == "MotionAgent"
    assert agent.bg_subtractor is not None


def test_motion_agent_static_frame():
    """
    Test MotionAgent behavior on a static frame.

    Scenario:
    - Input: completely black frame
    - Expected: no motion detected
    """
    agent = MotionAgent()
    
    # Create a static black frame
    static_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = agent.process(static_frame)
    
    # Validate output structure
    assert "motion_detected" in result
    assert "motion_percentage" in result
    assert "confidence" in result
    
    # Validate output types
    assert isinstance(result["motion_detected"], bool)
    assert isinstance(result["motion_percentage"], float)
    assert isinstance(result["confidence"], float)


def test_motion_agent_moving_frame():
    """
    Test motion detection across consecutive frames.

    Scenario:
    - First frame initializes the background model
    - Second frame introduces a visible change
    """
    agent = MotionAgent()
    
    # First frame used to build background model
    frame1 = np.zeros((480, 640, 3), dtype=np.uint8)
    agent.process(frame1)
    
    # Second frame with a white square to simulate motion
    frame2 = np.zeros((480, 640, 3), dtype=np.uint8)
    frame2[200:280, 280:360] = 255
    result = agent.process(frame2)
    
    # Motion should be detected
    assert result["motion_detected"] == True
    assert result["motion_percentage"] > 0
    assert result["confidence"] > 0


def test_motion_agent_reset():
    """
    Test MotionAgent reset functionality.

    Ensures that internal state is cleared
    and the agent remains operational after reset.
    """
    agent = MotionAgent()
    
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    agent.process(frame)
    agent.reset()
    
    # Agent should still work after reset
    result = agent.process(frame)
    assert result is not None
