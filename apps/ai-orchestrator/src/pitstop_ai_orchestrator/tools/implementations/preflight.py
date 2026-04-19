from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


class RunPreflightTool(BaseTool):
    name = "preflight.run"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        job_id = kwargs["job_id"]
        trace_id = kwargs.get("trace_id")
        payload = {key: value for key, value in kwargs.items() if key not in {"job_id", "trace_id"}}
        data = self.client.post(f"jobs/{job_id}/preflight", payload, trace_id=trace_id)
        status = data.get("status", "unknown")
        issues = len(data.get("issues", []))
        return ToolResult(tool=self.name, ok=True, data=data, summary=f"Preflight {status} con {issues} incidencias")
