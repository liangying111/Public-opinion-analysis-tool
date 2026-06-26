from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseAgent(ABC):
    name: str = "base"
    description: str = ""

    @abstractmethod
    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        pass

    def __repr__(self):
        return f"<Agent: {self.name}>"
