from pitstop_ai_orchestrator.domain.models import ExecutionPlan, ToolResult
from pitstop_ai_orchestrator.tools.registry import ToolRegistry

class ToolRunner:
    def __init__(self) -> None:
        self.registry = ToolRegistry()

    def run_plan(self, plan: ExecutionPlan, *, trace_id: str | None = None) -> list[ToolResult]:
        results: list[ToolResult] = []
        for step in plan.steps:
            tool = self.registry.get(step.tool)
            results.append(tool.run(**step.args, trace_id=trace_id))
        return results
