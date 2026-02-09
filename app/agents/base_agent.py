from abc import ABC, abstractmethod
from typing import Any, Dict
import logging


class BaseAgent(ABC):
    """
    Abstract base class for all processing agents.
    Pattern: Template Method
    Enforces a common interface across agents.
    """
    
    def __init__(self, name: str):
        """
        Initialize the agent with a unique name.
        """
        self.name = name
        self.logger = logging.getLogger(name)
    
    @abstractmethod
    def process(self, frame: Any) -> Dict[str, Any]:
        """
        Process a single video frame.
        Must be implemented by all concrete agents.
        """
        pass
    
    def log_result(self, result: Dict[str, Any]) -> None:
        """
        Standardized logging for agent outputs.
        """
        self.logger.info(f"[{self.name}] Result: {result}")
