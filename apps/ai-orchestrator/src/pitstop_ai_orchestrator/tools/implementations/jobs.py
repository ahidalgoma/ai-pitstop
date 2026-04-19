from pitstop_ai_orchestrator.domain.models import ToolResult
from pitstop_ai_orchestrator.tools.base import BaseTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


class ListJobsTool(BaseTool):
    name = "jobs.list"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        trace_id = kwargs.pop("trace_id", None)
        data = self.client.get("jobs", params=kwargs, trace_id=trace_id)
        total = data.get("total", 0)
        return ToolResult(tool=self.name, ok=True, data=data, summary=f"{total} jobs recuperados")


class GetJobTool(BaseTool):
    name = "jobs.get"

    def __init__(self, client: PitstopClient | None = None) -> None:
        self.client = client or PitstopClient()

    def run(self, **kwargs) -> ToolResult:
        job_id = kwargs["job_id"]
        trace_id = kwargs.get("trace_id")
        data = self.client.get(f"jobs/{job_id}", trace_id=trace_id)
        status = data.get("status", "unknown")
        return ToolResult(tool=self.name, ok=True, data=data, summary=f"Job {job_id} recuperado con estado {status}")
