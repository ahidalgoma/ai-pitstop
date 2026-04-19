from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Response
from pitstop_ai_orchestrator.schemas.requests import ChatRequest, PlanConfirmationRequest
from pitstop_ai_orchestrator.schemas.responses import ChatResponse, PlanExecutionResponse
from pitstop_ai_orchestrator.services.orchestrator_service import OrchestratorService
from pitstop_ai_orchestrator.services.policy_checker import AuthorizationError

router = APIRouter(tags=["copilot"])
service = OrchestratorService()


def resolve_trace_id(incoming_trace_id: str | None) -> str:
    return incoming_trace_id or str(uuid4())


@router.post("/copilot/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    response: Response,
    x_trace_id: str | None = Header(default=None, alias="X-Trace-ID"),
) -> ChatResponse:
    trace_id = resolve_trace_id(x_trace_id)
    response.headers["X-Trace-ID"] = trace_id
    return await service.handle_chat(request, trace_id=trace_id)

@router.post("/copilot/plans/{plan_id}/confirm", response_model=PlanExecutionResponse)
async def confirm_plan(
    plan_id: str,
    request: PlanConfirmationRequest,
    response: Response,
    x_trace_id: str | None = Header(default=None, alias="X-Trace-ID"),
) -> PlanExecutionResponse:
    trace_id = resolve_trace_id(x_trace_id)
    response.headers["X-Trace-ID"] = trace_id
    try:
        if not request.approved:
            return await service.reject_plan(
                plan_id=plan_id,
                approver=request.approver,
                approver_role=request.approver_role,
                trace_id=trace_id,
                comment=request.comment,
            )
        return await service.execute_confirmed_plan(
            plan_id=plan_id,
            approver=request.approver,
            approver_role=request.approver_role,
            trace_id=trace_id,
            comment=request.comment,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AuthorizationError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
