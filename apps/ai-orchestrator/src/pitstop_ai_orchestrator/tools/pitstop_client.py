import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx

from pitstop_ai_orchestrator.core.config import Settings, get_settings


class PitstopClient:
    def __init__(self, settings: Settings | None = None) -> None:
        settings = settings or get_settings()
        self.base_url = settings.pitstop_base_url.rstrip("/")
        self.mode = settings.pitstop_mode.lower()
        self.timeout = settings.request_timeout_seconds
        self.access_token = settings.pitstop_access_token
        self.mock_data_dir = Path(settings.pitstop_mock_data_dir)

    def get(self, path: str, params: dict[str, Any] | None = None, *, trace_id: str | None = None) -> dict[str, Any]:
        if self.mode == "mock":
            return self._mock_get(path, params or {})

        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/{path.lstrip('/')}",
                params=params,
                headers=self._build_headers(trace_id=trace_id),
            )
            response.raise_for_status()
            return response.json()

    def post(self, path: str, payload: dict[str, Any], *, trace_id: str | None = None) -> dict[str, Any]:
        if self.mode == "mock":
            return self._mock_post(path, payload)

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/{path.lstrip('/')}",
                json=payload,
                headers=self._build_headers(trace_id=trace_id),
            )
            response.raise_for_status()
            return response.json()

    def _build_headers(self, *, trace_id: str | None = None) -> dict[str, str]:
        headers = {"X-Trace-ID": trace_id or str(uuid4())}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    def _mock_get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        normalized = path.strip("/")
        if normalized == "jobs":
            fixture = self._load_fixture("jobs.list.response.json")
            return self._apply_jobs_filters(fixture, params)
        if normalized.startswith("jobs/"):
            job_id = normalized.split("/", maxsplit=1)[1]
            fixture = self._load_fixture("jobs.get.response.json")
            fixture["job_id"] = job_id
            return fixture
        raise KeyError(f"No mock fixture configured for GET {path}")

    def _mock_post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        segments = path.strip("/").split("/")
        if len(segments) == 3 and segments[0] == "jobs" and segments[2] == "preflight":
            fixture = self._load_fixture("preflight.run.response.json")
            fixture["job_id"] = segments[1]
            return fixture
        if len(segments) == 3 and segments[0] == "jobs" and segments[2] == "correct":
            fixture = self._load_fixture("corrections.apply.response.json")
            fixture["job_id"] = segments[1]
            fixture["dry_run"] = payload.get("dry_run", True)
            fixture["action_list_id"] = payload.get("action_list_id")
            return fixture
        if len(segments) == 3 and segments[0] == "jobs" and segments[2] == "route":
            fixture = self._load_fixture("routing.evaluate.response.json")
            fixture["job_id"] = segments[1]
            if "rule_id" in payload:
                fixture["matched_rule"] = payload["rule_id"]
            return fixture
        if len(segments) == 3 and segments[0] == "jobs" and segments[2] == "split":
            fixture = self._load_fixture("transformations.split.response.json")
            fixture["job_id"] = segments[1]
            fixture["parameters"] = {**fixture.get("parameters", {}), **payload}
            return fixture
        raise KeyError(f"No mock fixture configured for POST {path}")

    def _load_fixture(self, filename: str) -> dict[str, Any]:
        fixture_path = self.mock_data_dir / filename
        with fixture_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _apply_jobs_filters(self, fixture: dict[str, Any], params: dict[str, Any]) -> dict[str, Any]:
        items = fixture.get("items", [])
        status = params.get("status")
        if status:
            items = [item for item in items if item.get("status") == status]

        skip = int(params.get("skip", 0))
        limit = int(params.get("limit", len(items) or fixture.get("total", 0)))
        paginated = items[skip : skip + limit]

        return {
            **fixture,
            "items": paginated,
            "total": len(items),
            "skip": skip,
            "limit": limit,
        }
