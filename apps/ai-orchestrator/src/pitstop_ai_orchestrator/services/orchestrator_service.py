from uuid import uuid4

from pitstop_ai_orchestrator.domain.models import TaskType
from pitstop_ai_orchestrator.memory.session_memory import SessionMemory
from pitstop_ai_orchestrator.schemas.requests import ChatRequest
from pitstop_ai_orchestrator.schemas.responses import ChatResponse, PlanExecutionResponse
from pitstop_ai_orchestrator.services.approval_manager import ApprovalManager
from pitstop_ai_orchestrator.services.audit_service import AuditService
from pitstop_ai_orchestrator.services.context_manager import ContextManager
from pitstop_ai_orchestrator.services.intent_router import IntentRouter
from pitstop_ai_orchestrator.services.planner import Planner
from pitstop_ai_orchestrator.services.policy_checker import PolicyChecker
from pitstop_ai_orchestrator.services.response_renderer import ResponseRenderer
from pitstop_ai_orchestrator.services.tool_runner import ToolRunner


class OrchestratorService:
    def __init__(
        self,
        *,
        approvals: ApprovalManager | None = None,
        intent_router: IntentRouter | None = None,
        context_manager: ContextManager | None = None,
        planner: Planner | None = None,
        policy_checker: PolicyChecker | None = None,
        tool_runner: ToolRunner | None = None,
        renderer: ResponseRenderer | None = None,
        audit: AuditService | None = None,
        session_memory: SessionMemory | None = None,
    ) -> None:
        self.approvals = approvals or ApprovalManager()
        self.intent_router = intent_router or IntentRouter()
        self.context_manager = context_manager or ContextManager()
        self.planner = planner or Planner()
        self.policy_checker = policy_checker or PolicyChecker()
        self.tool_runner = tool_runner or ToolRunner()
        self.renderer = renderer or ResponseRenderer()
        self.audit = audit or AuditService()
        self.session_memory = session_memory or SessionMemory()

    async def handle_chat(self, request: ChatRequest, *, trace_id: str) -> ChatResponse:
        conversation_id = request.conversation_id or str(uuid4())
        task_type = self.intent_router.classify(request.message)
        previous_summary = await self.session_memory.get_summary(conversation_id)
        context = self.context_manager.build(goal=request.message, user_role=request.user_role, task_type=task_type, entities=request.context)
        if previous_summary:
            context.facts.append(f"Resumen previo de sesion: {previous_summary}")

        await self.audit.record_event(
            conversation_id=conversation_id,
            event_type="prompt_received",
            trace_id=trace_id,
            user_role=request.user_role,
            payload={"message": request.message, "context": request.context, "task_type": task_type.value},
        )
        if task_type == TaskType.QUERY:
            response = ChatResponse(
                conversation_id=conversation_id,
                trace_id=trace_id,
                message=self.renderer.render_query(request.message),
                facts=context.facts,
            )
            await self.session_memory.save_summary(conversation_id, response.message, context.facts)
            await self.audit.record_event(
                conversation_id=conversation_id,
                event_type="response_sent",
                trace_id=trace_id,
                user_role=request.user_role,
                payload=response.model_dump(mode="json"),
            )
            return response

        plan = self.planner.build_plan(task_type=task_type, context=context)
        if plan is None:
            return ChatResponse(conversation_id=conversation_id, trace_id=trace_id, message="No se pudo construir plan.")

        plan.conversation_id = conversation_id
        plan.requested_by_role = request.user_role
        requires_confirmation = self.policy_checker.requires_confirmation(plan)
        required_approval_role = self.policy_checker.required_approval_role(plan)
        await self.approvals.store(
            conversation_id=conversation_id,
            user_role=request.user_role,
            plan=plan,
            requires_confirmation=requires_confirmation,
            required_approval_role=required_approval_role,
        )
        await self.audit.record_plan(plan, trace_id=trace_id)
        await self.session_memory.save_summary(conversation_id, plan.summary, context.facts)

        response = ChatResponse(
            conversation_id=conversation_id,
            trace_id=trace_id,
            message=self.renderer.render_plan_message(plan, requires_confirmation),
            plan=plan,
            requires_confirmation=requires_confirmation,
            facts=context.facts,
        )
        await self.audit.record_event(
            conversation_id=conversation_id,
            event_type="response_sent",
            trace_id=trace_id,
            user_role=request.user_role,
            plan_id=str(plan.plan_id),
            payload=response.model_dump(mode="json"),
        )
        return response

    async def reject_plan(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        *,
        trace_id: str,
        comment: str | None = None,
    ) -> PlanExecutionResponse:
        plan = await self.approvals.reject(plan_id, approver, approver_role, comment)
        await self.audit.record_approval(
            plan=plan,
            approver=approver,
            approver_role=approver_role,
            approved=False,
            trace_id=trace_id,
            comment=comment,
        )
        return PlanExecutionResponse(plan_id=plan.plan_id, trace_id=trace_id, approved=False, message="Plan rechazado.")

    async def execute_confirmed_plan(
        self,
        plan_id: str,
        approver: str,
        approver_role: str,
        *,
        trace_id: str,
        comment: str | None = None,
    ) -> PlanExecutionResponse:
        plan = await self.approvals.approve(plan_id, approver, approver_role, comment)
        await self.audit.record_approval(
            plan=plan,
            approver=approver,
            approver_role=approver_role,
            approved=True,
            trace_id=trace_id,
            comment=comment,
        )
        results = self.tool_runner.run_plan(plan, trace_id=trace_id)
        await self.approvals.mark_executed(plan_id)
        audit_id = await self.audit.record_execution(plan, results, approver, trace_id=trace_id)
        return PlanExecutionResponse(
            plan_id=plan.plan_id,
            trace_id=trace_id,
            approved=True,
            message=self.renderer.render_execution_message(results),
            results=results,
            audit_id=audit_id,
        )
