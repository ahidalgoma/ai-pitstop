from pitstop_ai_orchestrator.domain.models import ExecutionPlan, RiskLevel, ToolCall
from pitstop_ai_orchestrator.services.policy_checker import AuthorizationError, PolicyChecker


def _plan(*steps: ToolCall) -> ExecutionPlan:
    return ExecutionPlan(
        goal="plan de prueba",
        summary="resumen",
        steps=list(steps),
    )


def test_policy_checker_requires_supervisor_for_l2() -> None:
    checker = PolicyChecker()
    plan = _plan(ToolCall(tool="corrections.apply", args={"job_id": "job-1"}, risk=RiskLevel.L2, requires_confirmation=True))

    assert checker.required_approval_role(plan) == "supervisor"
    checker.ensure_approval_allowed(plan, "supervisor")


def test_policy_checker_requires_admin_for_l3() -> None:
    checker = PolicyChecker()
    plan = _plan(ToolCall(tool="dangerous.tool", args={"job_id": "job-1"}, risk=RiskLevel.L3, requires_confirmation=True))

    assert checker.required_approval_role(plan) == "admin"
    try:
        checker.ensure_approval_allowed(plan, "supervisor")
    except AuthorizationError as exc:
        assert "Se requiere 'admin'" in str(exc)
    else:
        raise AssertionError("Se esperaba AuthorizationError para un rol insuficiente.")


def test_policy_checker_allows_confirmation_without_elevated_role_for_l1() -> None:
    checker = PolicyChecker()
    plan = _plan(ToolCall(tool="routing.evaluate", args={"job_id": "job-1"}, risk=RiskLevel.L1, requires_confirmation=True))

    assert checker.required_approval_role(plan) is None
    checker.ensure_approval_allowed(plan, "operator")
