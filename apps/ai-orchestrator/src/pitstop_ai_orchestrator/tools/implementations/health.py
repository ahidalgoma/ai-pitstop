from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool

class HealthTool(BaseTool):
    name = "health.get"

    def run(self, **kwargs) -> ToolResult:
        return ToolResult(tool=self.name, ok=True, data={"status": "ok"}, summary="Health local OK")
