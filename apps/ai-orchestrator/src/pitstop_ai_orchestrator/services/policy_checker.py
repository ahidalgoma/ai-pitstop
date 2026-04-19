from pitstop_ai_orchestrator.domain.models import ExecutionPlan, RiskLevel

ROLE_LEVELS = {
    "viewer": 0,
    "operator": 1,
    "supervisor": 2,
    "admin": 3,
}

REQUIRED_ROLE_BY_RISK = {
    RiskLevel.L2: "supervisor",
    RiskLevel.L3: "admin",
}


class AuthorizationError(Exception):
    """Raised when a role is not allowed to approve or execute a plan."""


class PolicyChecker:
    def requires_confirmation(self, plan: ExecutionPlan) -> bool:
        return any(step.requires_confirmation or step.risk in {RiskLevel.L2, RiskLevel.L3} for step in plan.steps)

    def required_approval_role(self, plan: ExecutionPlan) -> str | None:
        risks = {step.risk for step in plan.steps}
        if RiskLevel.L3 in risks:
            return REQUIRED_ROLE_BY_RISK[RiskLevel.L3]
        if RiskLevel.L2 in risks:
            return REQUIRED_ROLE_BY_RISK[RiskLevel.L2]
        return None

    def can_role_approve(self, approver_role: str, required_role: str | None) -> bool:
        if required_role is None:
            return True

        normalized_approver_role = approver_role.strip().lower()
        return ROLE_LEVELS.get(normalized_approver_role, -1) >= ROLE_LEVELS[required_role]

    def ensure_approval_allowed(self, plan: ExecutionPlan, approver_role: str) -> None:
        required_role = self.required_approval_role(plan)
        if self.can_role_approve(approver_role, required_role):
            return

        normalized_approver_role = approver_role.strip().lower()
        raise AuthorizationError(
            f"El rol '{normalized_approver_role}' no puede aprobar ni ejecutar este plan. "
            f"Se requiere '{required_role}' o superior."
        )
