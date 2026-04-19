from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


class ApplyCorrectionTool(BaseTool):
    name = "corrections.apply"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        job_id = kwargs["job_id"]
        trace_id = kwargs.get("trace_id")
        payload = {
            "action_list_id": kwargs.get("action_list_id", "REQUIRES_SELECTION"),
            "dry_run": kwargs.get("dry_run", True),
            "output_dir": kwargs.get("output_dir", "C:/pitstop/salida/corregidos"),
        }
        data = self.client.post(f"jobs/{job_id}/correct", payload, trace_id=trace_id)
        return ToolResult(tool=self.name, ok=True, data=data, summary="Correccion ejecutada")
