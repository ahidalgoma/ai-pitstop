from uuid import uuid4

from fastapi.testclient import TestClient

from pitstop_ai_orchestrator.api.routes import copilot as copilot_route
from pitstop_ai_orchestrator.domain.models import ExecutionPlan, RiskLevel, ToolCall, ToolResult
from pitstop_ai_orchestrator.main import app
from pitstop_ai_orchestrator.services.orchestrator_service import OrchestratorService
from pitstop_ai_orchestrator.services.policy_checker import AuthorizationError, PolicyChecker


class InMemoryApprovalManager:
    def __init__(self) -> None:
        self._plans: dict[str, ExecutionPlan] = {}
        self._plan_payloads: dict[str, dict] = {}
        self._statuses: dict[str, str] = {}
        self._required_roles: dict[str, str | None] = {}
        self._approved_snapshots: dict[str, dict] = {}
        self.approvals: list[dict[str, str | bool | None]] = []
        self._policy_checker = PolicyChecker()

    async def store(
        self,
        *,
        conversation_id: str,
        user_role: str,
        plan: ExecutionPlan,
        requires_confirmation: bool,
        required_approval_role: str | None = None,
    ) -> None:
        plan_id = str(plan.plan_id)
        self._plans[plan_id] = plan
        self._plan_payloads[plan_id] = plan.model_dump(mode="json")
        self._statuses[plan_id] = "pending_approval" if requires_confirmation else "ready"
        self._required_roles[plan_id] = required_approval_role

    async def approve(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        comment: str | None = None,
    ) -> ExecutionPlan:
        required_role = self._required_roles.get(plan_id)
        if not self._policy_checker.can_role_approve(approver_role, required_role):
            raise AuthorizationError(
                f"El rol '{approver_role}' no puede aprobar ni ejecutar el plan {plan_id}. "
                f"Se requiere '{required_role}' o superior."
            )

        plan_payload = self._plan_payloads[plan_id]
        plan = ExecutionPlan.model_validate(plan_payload)
        self._statuses[plan_id] = "approved"
        self._approved_snapshots[plan_id] = plan_payload
        self.approvals.append(
            {
                "plan_id": plan_id,
                "approved": True,
                "approver": approver,
                "approver_role": approver_role,
                "comment": comment,
            }
        )
        return plan

    async def reject(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        comment: str | None = None,
    ) -> ExecutionPlan:
        plan = ExecutionPlan.model_validate(self._plan_payloads[plan_id])
        self._statuses[plan_id] = "rejected"
        self.approvals.append(
            {
                "plan_id": plan_id,
                "approved": False,
                "approver": approver,
                "approver_role": approver_role,
                "comment": comment,
            }
        )
        return plan

    async def mark_executed(self, plan_id: str) -> None:
        self._statuses[plan_id] = "executed"


class InMemoryAuditService:
    def __init__(self) -> None:
        self.events: list[dict] = []

    async def record_event(
        self,
        *,
        conversation_id: str,
        event_type: str,
        trace_id: str | None = None,
        user_role: str | None = None,
        plan_id: str | None = None,
        tool_name: str | None = None,
        payload: dict | None = None,
    ) -> str:
        event_id = f"event-{len(self.events) + 1}"
        self.events.append(
            {
                "event_id": event_id,
                "conversation_id": conversation_id,
                "event_type": event_type,
                "trace_id": trace_id,
                "user_role": user_role,
                "plan_id": plan_id,
                "tool_name": tool_name,
                "payload": payload or {},
            }
        )
        return event_id

    async def record_plan(self, plan: ExecutionPlan, *, trace_id: str | None = None) -> str:
        return await self.record_event(
            conversation_id=plan.conversation_id or "unknown",
            event_type="plan_created",
            trace_id=trace_id,
            user_role=plan.requested_by_role,
            plan_id=str(plan.plan_id),
            payload=plan.model_dump(mode="json"),
        )

    async def record_approval(
        self,
        *,
        plan: ExecutionPlan,
        approver: str,
        approver_role: str,
        approved: bool,
        trace_id: str | None = None,
        comment: str | None = None,
    ) -> str:
        return await self.record_event(
            conversation_id=plan.conversation_id or "unknown",
            event_type="plan_confirmed",
            trace_id=trace_id,
            user_role=approver_role,
            plan_id=str(plan.plan_id),
            payload={"approved": approved, "approver": approver, "approver_role": approver_role, "comment": comment},
        )

    async def record_execution(
        self,
        plan: ExecutionPlan,
        results: list[ToolResult],
        approver: str,
        *,
        trace_id: str | None = None,
    ) -> str:
        for result in results:
            await self.record_event(
                conversation_id=plan.conversation_id or "unknown",
                event_type="tool_executed",
                trace_id=trace_id,
                user_role=approver,
                plan_id=str(plan.plan_id),
                tool_name=result.tool,
                payload=result.model_dump(mode="json"),
            )
        return await self.record_event(
            conversation_id=plan.conversation_id or "unknown",
            event_type="response_sent",
            trace_id=trace_id,
            user_role=approver,
            plan_id=str(plan.plan_id),
            payload={"results": [result.model_dump(mode="json") for result in results]},
        )


class InMemorySessionMemory:
    def __init__(self) -> None:
        self.summaries: dict[str, str] = {}

    async def save_summary(self, conversation_id: str, summary: str, facts: list[str] | None = None) -> None:
        self.summaries[conversation_id] = summary

    async def get_summary(self, conversation_id: str) -> str | None:
        return self.summaries.get(conversation_id)


class FakeToolRunner:
    def __init__(self) -> None:
        self.last_plan: ExecutionPlan | None = None

    def run_plan(self, plan: ExecutionPlan, *, trace_id: str | None = None) -> list[ToolResult]:
        self.last_plan = plan
        return [
            ToolResult(
                tool=step.tool,
                ok=True,
                data={"args": step.args, "trace_id": trace_id},
                summary=f"{step.tool} ejecutada",
            )
            for step in plan.steps
        ]


def _build_test_service() -> tuple[
    OrchestratorService,
    InMemoryApprovalManager,
    InMemoryAuditService,
    InMemorySessionMemory,
    FakeToolRunner,
]:
    approvals = InMemoryApprovalManager()
    audit = InMemoryAuditService()
    memory = InMemorySessionMemory()
    tool_runner = FakeToolRunner()
    service = OrchestratorService(
        approvals=approvals,
        audit=audit,
        session_memory=memory,
        tool_runner=tool_runner,
    )
    return service, approvals, audit, memory, tool_runner


def test_chat_query_returns_summary_without_plan(monkeypatch) -> None:
    service, _approvals, audit, memory, _tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    client = TestClient(app)
    response = client.post(
        "/v1/copilot/chat",
        json={"message": "Necesito el estado del sistema", "user_role": "viewer", "conversation_id": "conv-query"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["conversation_id"] == "conv-query"
    assert payload["trace_id"]
    assert payload["plan"] is None
    assert payload["requires_confirmation"] is False
    assert "Consulta recibida" in payload["message"]
    assert memory.summaries["conv-query"] == payload["message"]
    assert response.headers["X-Trace-ID"] == payload["trace_id"]
    assert [event["event_type"] for event in audit.events] == ["prompt_received", "response_sent"]


def test_chat_execution_creates_plan_requiring_confirmation(monkeypatch) -> None:
    service, approvals, audit, memory, _tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    client = TestClient(app)
    response = client.post(
        "/v1/copilot/chat",
        json={
            "message": "Aplica la correccion al job indicado",
            "user_role": "operator",
            "conversation_id": "conv-exec",
            "context": {"job_id": "job-123"},
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["trace_id"]
    assert payload["requires_confirmation"] is True
    assert payload["plan"]["conversation_id"] == "conv-exec"
    assert payload["plan"]["requested_by_role"] == "operator"
    assert payload["plan"]["steps"][1]["tool"] == "corrections.apply"
    assert approvals._statuses[payload["plan"]["plan_id"]] == "pending_approval"
    assert memory.summaries["conv-exec"] == payload["plan"]["summary"]
    assert [event["event_type"] for event in audit.events] == ["prompt_received", "plan_created", "response_sent"]


def test_confirm_plan_executes_steps_and_records_audit(monkeypatch) -> None:
    service, approvals, audit, _memory, tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    plan = ExecutionPlan(
        plan_id=uuid4(),
        conversation_id="conv-confirm",
        requested_by_role="operator",
        goal="Ejecutar correccion",
        summary="Ejecucion asistida",
        steps=[
            ToolCall(tool="jobs.list", args={"limit": 10}, risk=RiskLevel.L0),
            ToolCall(tool="corrections.apply", args={"job_id": "job-123", "dry_run": True}, risk=RiskLevel.L2, requires_confirmation=True),
        ],
    )

    plan_id = str(plan.plan_id)
    approvals._plans[plan_id] = plan
    approvals._plan_payloads[plan_id] = plan.model_dump(mode="json")
    approvals._required_roles[plan_id] = "supervisor"
    approvals._statuses[plan_id] = "pending_approval"

    client = TestClient(app)
    response = client.post(
        f"/v1/copilot/plans/{plan.plan_id}/confirm",
        json={"approved": True, "approver": "supervisor-demo", "approver_role": "supervisor", "comment": "adelante"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["trace_id"]
    assert payload["approved"] is True
    assert len(payload["results"]) == 2
    assert payload["results"][0]["data"]["trace_id"] == payload["trace_id"]
    assert approvals._statuses[str(plan.plan_id)] == "executed"
    assert tool_runner.last_plan is not None
    assert tool_runner.last_plan.steps[1].args["dry_run"] is True
    assert [event["event_type"] for event in audit.events] == ["plan_confirmed", "tool_executed", "tool_executed", "response_sent"]


def test_intent_router_accepts_accentless_proposal(monkeypatch) -> None:
    service, _approvals, _audit, _memory, _tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    client = TestClient(app)
    response = client.post(
        "/v1/copilot/chat",
        json={"message": "Propon una estrategia para los jobs fallidos", "user_role": "operator"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["plan"] is not None
    assert payload["plan"]["steps"][0]["tool"] == "jobs.list"


def test_confirm_plan_rejects_insufficient_role_for_l2(monkeypatch) -> None:
    service, approvals, _audit, _memory, _tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    plan = ExecutionPlan(
        plan_id=uuid4(),
        conversation_id="conv-l2-auth",
        requested_by_role="operator",
        goal="Ejecutar correccion",
        summary="Ejecucion asistida",
        steps=[
            ToolCall(tool="jobs.list", args={"limit": 10}, risk=RiskLevel.L0),
            ToolCall(tool="corrections.apply", args={"job_id": "job-123", "dry_run": True}, risk=RiskLevel.L2, requires_confirmation=True),
        ],
    )

    plan_id = str(plan.plan_id)
    approvals._plans[plan_id] = plan
    approvals._plan_payloads[plan_id] = plan.model_dump(mode="json")
    approvals._required_roles[plan_id] = "supervisor"
    approvals._statuses[plan_id] = "pending_approval"

    client = TestClient(app)
    response = client.post(
        f"/v1/copilot/plans/{plan.plan_id}/confirm",
        json={"approved": True, "approver": "operator-demo", "approver_role": "operator", "comment": "intento sin permiso"},
    )

    assert response.status_code == 403
    assert "requiere 'supervisor'" in response.json()["detail"]
    assert approvals._statuses[plan_id] == "pending_approval"


def test_confirm_plan_executes_approved_snapshot_not_mutated_live_plan(monkeypatch) -> None:
    service, approvals, _audit, _memory, tool_runner = _build_test_service()
    monkeypatch.setattr(copilot_route, "service", service)

    plan = ExecutionPlan(
        plan_id=uuid4(),
        conversation_id="conv-snapshot",
        requested_by_role="operator",
        goal="Ejecutar correccion",
        summary="Ejecucion con snapshot",
        steps=[
            ToolCall(tool="jobs.list", args={"limit": 10}, risk=RiskLevel.L0),
            ToolCall(tool="corrections.apply", args={"job_id": "job-123", "dry_run": True}, risk=RiskLevel.L2, requires_confirmation=True),
        ],
    )

    plan_id = str(plan.plan_id)
    approvals._plans[plan_id] = plan
    approvals._plan_payloads[plan_id] = plan.model_dump(mode="json")
    approvals._required_roles[plan_id] = "supervisor"
    approvals._statuses[plan_id] = "pending_approval"

    approvals._plans[plan_id].steps[1].args["dry_run"] = False

    client = TestClient(app)
    response = client.post(
        f"/v1/copilot/plans/{plan.plan_id}/confirm",
        json={"approved": True, "approver": "supervisor-demo", "approver_role": "supervisor"},
    )

    assert response.status_code == 200
    assert tool_runner.last_plan is not None
    assert tool_runner.last_plan.steps[1].args["dry_run"] is True
    payload = response.json()
    assert payload["results"][1]["data"]["args"]["dry_run"] is True
