from typing import Any
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    user_role: str = "operator"
    conversation_id: str | None = None
    context: dict[str, Any] = Field(default_factory=dict)

class PlanConfirmationRequest(BaseModel):
    approved: bool
    approver: str
    approver_role: str = "operator"
    comment: str | None = None
