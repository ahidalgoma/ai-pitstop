from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


class EvaluateRoutingTool(BaseTool):
    name = "routing.evaluate"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        job_id = kwargs["job_id"]
        trace_id = kwargs.get("trace_id")
        payload = {key: value for key, value in kwargs.items() if key not in {"job_id", "trace_id"}}
        data = self.client.post(f"jobs/{job_id}/route", payload, trace_id=trace_id)
        matched_rule = data.get("matched_rule")
        summary = f"Routing evaluado: {matched_rule}" if matched_rule else "Routing evaluado sin regla aplicable"
        return ToolResult(tool=self.name, ok=True, data=data, summary=summary)
