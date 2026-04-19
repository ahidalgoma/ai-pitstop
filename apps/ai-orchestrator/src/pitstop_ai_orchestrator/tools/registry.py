from pitstop_ai_orchestrator.tools.implementations.health import HealthTool
from pitstop_ai_orchestrator.tools.implementations.jobs import GetJobTool, ListJobsTool
from pitstop_ai_orchestrator.tools.implementations.preflight import RunPreflightTool
from pitstop_ai_orchestrator.tools.implementations.routing import EvaluateRoutingTool
from pitstop_ai_orchestrator.tools.implementations.transformations import SplitTransformationTool
from pitstop_ai_orchestrator.tools.implementations.corrections import ApplyCorrectionTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools = {
            "health.get": HealthTool(),
            "jobs.list": ListJobsTool(),
            "jobs.get": GetJobTool(),
            "preflight.run": RunPreflightTool(),
            "routing.evaluate": EvaluateRoutingTool(),
            "transformations.split": SplitTransformationTool(),
            "corrections.apply": ApplyCorrectionTool(),
        }

    def get(self, tool_name: str):
        return self._tools[tool_name]
