from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pitstop_ai_orchestrator.db.models import AuditEventRecord
from pitstop_ai_orchestrator.db.session import get_session_factory
from pitstop_ai_orchestrator.domain.models import ExecutionPlan, ToolResult


class AuditService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession] | None = None) -> None:
        self._session_factory = session_factory or get_session_factory()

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
        event_id = uuid4()
        event_payload = payload or {}
        if trace_id is not None:
            event_payload = {**event_payload, "trace_id": trace_id}
        async with self._session_factory() as session:
            session.add(
                AuditEventRecord(
                    event_id=event_id,
                    conversation_id=conversation_id,
                    event_type=event_type,
                    user_role=user_role,
                    plan_id=plan_id,
                    tool_name=tool_name,
                    payload=event_payload,
                )
            )
            await session.commit()
        return str(event_id)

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
            user_role=plan.requested_by_role,
            plan_id=str(plan.plan_id),
            payload={
                "approved": approved,
                "approver": approver,
                "approver_role": approver_role,
                "comment": comment,
            },
        )

    async def record_execution(
        self,
        plan: ExecutionPlan,
        results: list[ToolResult],
        approver: str,
        *,
        trace_id: str | None = None,
    ) -> str:
        last_event_id = ""
        for result in results:
            last_event_id = await self.record_event(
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
        ) or last_event_id
