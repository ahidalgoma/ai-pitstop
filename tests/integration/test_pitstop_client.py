from pathlib import Path

import httpx

from pitstop_ai_orchestrator.core.config import Settings
from pitstop_ai_orchestrator.tools.pitstop_client import PitstopClient


def test_mock_jobs_list_filters_and_paginates() -> None:
    settings = Settings(
        PITSTOP_MODE="mock",
        PITSTOP_MOCK_DATA_DIR=str(Path("apps/ai-orchestrator/fixtures/pitstop")),
    )
    client = PitstopClient(settings=settings)

    response = client.get("jobs", params={"status": "FAILED", "limit": 1})

    assert response["total"] == 2
    assert response["limit"] == 1
    assert len(response["items"]) == 1
    assert response["items"][0]["status"] == "FAILED"


def test_mock_correction_injects_job_and_payload() -> None:
    settings = Settings(
        PITSTOP_MODE="mock",
        PITSTOP_MOCK_DATA_DIR=str(Path("apps/ai-orchestrator/fixtures/pitstop")),
    )
    client = PitstopClient(settings=settings)

    response = client.post("jobs/job-321/correct", {"dry_run": False, "action_list_id": "fix-01"})

    assert response["job_id"] == "job-321"
    assert response["dry_run"] is False
    assert response["action_list_id"] == "fix-01"


def test_mock_get_job_returns_fixture_with_requested_id() -> None:
    settings = Settings(
        PITSTOP_MODE="mock",
        PITSTOP_MOCK_DATA_DIR=str(Path("apps/ai-orchestrator/fixtures/pitstop")),
    )
    client = PitstopClient(settings=settings)

    response = client.get("jobs/job-654")

    assert response["job_id"] == "job-654"
    assert response["status"] == "FAILED"
    assert len(response["errors"]) == 1


def test_mock_preflight_route_and_split_use_expected_fixtures() -> None:
    settings = Settings(
        PITSTOP_MODE="mock",
        PITSTOP_MOCK_DATA_DIR=str(Path("apps/ai-orchestrator/fixtures/pitstop")),
    )
    client = PitstopClient(settings=settings)

    preflight = client.post("jobs/job-100/preflight", {})
    routing = client.post("jobs/job-100/route", {"rule_id": "route-fast-track"})
    split = client.post("jobs/job-100/split", {"pages_per_split": 3})

    assert preflight["job_id"] == "job-100"
    assert preflight["status"] == "completed"
    assert routing["matched_rule"] == "route-fast-track"
    assert split["job_id"] == "job-100"
    assert split["parameters"]["pages_per_split"] == 3


def test_http_mode_sends_trace_and_optional_auth(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class DummyResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, bool]:
            return {"ok": True}

    class DummyClient:
        def __init__(self, *, timeout: int) -> None:
            captured["timeout"] = timeout

        def __enter__(self) -> "DummyClient":
            return self

        def __exit__(self, exc_type, exc, tb) -> None:
            return None

        def get(self, url: str, params=None, headers=None) -> DummyResponse:
            captured["url"] = url
            captured["params"] = params
            captured["headers"] = headers
            return DummyResponse()

    monkeypatch.setattr(httpx, "Client", DummyClient)

    settings = Settings(
        PITSTOP_MODE="http",
        PITSTOP_API_BASE_URL="http://localhost:8000/v1",
        PITSTOP_ACCESS_TOKEN="token-123",
        request_timeout_seconds=9,
    )
    client = PitstopClient(settings=settings)

    response = client.get("jobs", params={"limit": 5}, trace_id="trace-demo-123")

    assert response == {"ok": True}
    assert captured["timeout"] == 9
    assert captured["url"] == "http://localhost:8000/v1/jobs"
    assert captured["params"] == {"limit": 5}
    assert captured["headers"]["Authorization"] == "Bearer token-123"
    assert captured["headers"]["X-Trace-ID"] == "trace-demo-123"
