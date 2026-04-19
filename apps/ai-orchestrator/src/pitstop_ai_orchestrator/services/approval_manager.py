from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pitstop_ai_orchestrator.db.models import ExecutionPlanRecord, PlanApprovalRecord
from pitstop_ai_orchestrator.db.session import get_session_factory
from pitstop_ai_orchestrator.domain.models import ExecutionPlan
from pitstop_ai_orchestrator.services.policy_checker import AuthorizationError, PolicyChecker


class ApprovalManager:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession] | None = None,
        policy_checker: PolicyChecker | None = None,
    ) -> None:
        self._session_factory = session_factory or get_session_factory()
        self._policy_checker = policy_checker or PolicyChecker()

    async def store(
        self,
        *,
        conversation_id: str,
        user_role: str,
        plan: ExecutionPlan,
        requires_confirmation: bool,
        required_approval_role: str | None = None,
    ) -> None:
        plan_payload = plan.model_dump(mode="json")
        async with self._session_factory() as session:
            session.add(
                ExecutionPlanRecord(
                    plan_id=plan.plan_id,
                    conversation_id=conversation_id,
                    user_role=user_role,
                    goal=plan.goal,
                    summary=plan.summary,
                    plan_payload=plan_payload,
                    approved_plan_payload=None,
                    status="pending_approval" if requires_confirmation else "ready",
                    requires_confirmation=requires_confirmation,
                    required_approval_role=required_approval_role,
                )
            )
            await session.commit()

    async def approve(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        comment: str | None = None,
    ) -> ExecutionPlan:
        async with self._session_factory() as session:
            record = await self._load_plan_record(session, plan_id)
            if record.status == "rejected":
                raise ValueError(f"El plan {plan_id} ya fue rechazado.")
            if record.status == "executed":
                raise ValueError(f"El plan {plan_id} ya fue ejecutado.")
            if record.requires_confirmation and not self._policy_checker.can_role_approve(
                approver_role,
                record.required_approval_role,
            ):
                raise AuthorizationError(
                    f"El rol '{approver_role.strip().lower()}' no puede aprobar ni ejecutar el plan {plan_id}. "
                    f"Se requiere '{record.required_approval_role}' o superior."
                )

            approved_plan_payload = record.plan_payload
            record.status = "approved"
            record.approved_at = datetime.now(timezone.utc)
            record.approved_plan_payload = approved_plan_payload
            session.add(
                PlanApprovalRecord(
                    approval_id=uuid4(),
                    plan_id=record.plan_id,
                    approved=True,
                    approver=approver,
                    approver_role=approver_role,
                    comment=comment,
                )
            )
            await session.commit()
            return ExecutionPlan.model_validate(approved_plan_payload)

    async def reject(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        comment: str | None = None,
    ) -> ExecutionPlan:
        async with self._session_factory() as session:
            record = await self._load_plan_record(session, plan_id)
            if record.status == "executed":
                raise ValueError(f"El plan {plan_id} ya fue ejecutado.")

            record.status = "rejected"
            session.add(
                PlanApprovalRecord(
                    approval_id=uuid4(),
                    plan_id=record.plan_id,
                    approved=False,
                    approver=approver,
                    approver_role=approver_role,
                    comment=comment,
                )
            )
            await session.commit()
            return ExecutionPlan.model_validate(record.plan_payload)

    async def mark_executed(self, plan_id: str) -> None:
        async with self._session_factory() as session:
            record = await self._load_plan_record(session, plan_id)
            record.status = "executed"
            record.executed_at = datetime.now(timezone.utc)
            await session.commit()

    async def _load_plan_record(self, session: AsyncSession, plan_id: str) -> ExecutionPlanRecord:
        try:
            plan_uuid = UUID(plan_id)
        except ValueError as exc:
            raise KeyError(f"Plan no encontrado: {plan_id}") from exc

        record = await session.get(ExecutionPlanRecord, plan_uuid)
        if record is None:
            raise KeyError(f"Plan no encontrado: {plan_id}")
        return record
