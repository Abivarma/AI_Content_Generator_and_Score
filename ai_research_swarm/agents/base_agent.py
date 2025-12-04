from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseAgent(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def run(self, input_data: Any) -> Any:
        """
        Execute the agent's task.
        :param input_data: Input data for the agent.
        :return: Result of the agent's task.
        """
        pass

    def log(self, message: str):
        print(f"[{self.name}] {message}")
