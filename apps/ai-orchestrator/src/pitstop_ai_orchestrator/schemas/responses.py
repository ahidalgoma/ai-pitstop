from typing import Any
from uuid import UUID
from pydantic import BaseModel, Field
from pitstop_ai_orchestrator.domain.models import ExecutionPlan, ToolResult

class ChatResponse(BaseModel):
    conversation_id: str
    trace_id: str
    message: str
    plan: ExecutionPlan | None = None
    requires_confirmation: bool = False
    facts: list[str] = Field(default_factory=list)

class PlanExecutionResponse(BaseModel):
    plan_id: UUID | str
    trace_id: str
    approved: bool
    message: str
    results: list[ToolResult] = Field(default_factory=list)
    audit_id: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)
