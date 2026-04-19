from pathlib import Path

from pitstop_ai_orchestrator.core.config import Settings
from pitstop_ai_orchestrator.tools.implementations.jobs import GetJobTool, ListJobsTool
from pitstop_ai_orchestrator.tools.implementations.preflight import RunPreflightTool
from pitstop_ai_orchestrator.tools.implementations.routing import EvaluateRoutingTool
from pitstop_ai_orchestrator.tools.implementations.transformations import SplitTransformationTool
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient
from pitstop_ai_orchestrator.tools.registry import ToolRegistry


def _build_mock_client() -> PitstopClient:
    settings = Settings(
        PITSTOP_MODE="mock",
        PITSTOP_MOCK_DATA_DIR=str(Path("apps/ai-orchestrator/fixtures/pitstop")),
    )
    return PitstopClient(settings=settings)


def test_tool_registry_exposes_full_p0_catalog() -> None:
    registry = ToolRegistry()

    assert registry.get("health.get").name == "health.get"
    assert registry.get("jobs.list").name == "jobs.list"
    assert registry.get("jobs.get").name == "jobs.get"
    assert registry.get("preflight.run").name == "preflight.run"
    assert registry.get("routing.evaluate").name == "routing.evaluate"
    assert registry.get("transformations.split").name == "transformations.split"
    assert registry.get("corrections.apply").name == "corrections.apply"


def test_new_p0_tools_run_with_mock_client() -> None:
    client = _build_mock_client()

    job = GetJobTool(client=client).run(job_id="job-900")
    preflight = RunPreflightTool(client=client).run(job_id="job-900")
    routing = EvaluateRoutingTool(client=client).run(job_id="job-900", rule_id="route-priority")
    split = SplitTransformationTool(client=client).run(job_id="job-900", pages_per_split=4)
    listing = ListJobsTool(client=client).run(status="FAILED")

    assert job.ok is True
    assert job.data["job_id"] == "job-900"
    assert preflight.data["status"] == "completed"
    assert routing.data["matched_rule"] == "route-priority"
    assert split.data["parameters"]["pages_per_split"] == 4
    assert listing.data["total"] == 2
