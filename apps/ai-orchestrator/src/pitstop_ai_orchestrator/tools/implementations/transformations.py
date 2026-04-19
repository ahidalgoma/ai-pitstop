from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


class SplitTransformationTool(BaseTool):
    name = "transformations.split"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        job_id = kwargs["job_id"]
        trace_id = kwargs.get("trace_id")
        payload = {key: value for key, value in kwargs.items() if key not in {"job_id", "trace_id"}}
        data = self.client.post(f"jobs/{job_id}/split", payload, trace_id=trace_id)
        outputs = len(data.get("output_paths", []))
        return ToolResult(tool=self.name, ok=True, data=data, summary=f"Split ejecutado con {outputs} salidas")
