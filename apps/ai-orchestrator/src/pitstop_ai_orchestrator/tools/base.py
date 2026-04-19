from abc import ABC, abstractmethod
from typing import Any
from pitstop_ai_orchestrator.domain.models import ToolResult

class BaseTool(ABC):
    name: str

    @abstractmethod
    def run(self, **kwargs: Any) -> ToolResult:
        raise NotImplementedError
