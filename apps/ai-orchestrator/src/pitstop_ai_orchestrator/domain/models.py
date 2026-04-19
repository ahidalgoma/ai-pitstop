from enum import Enum
from typing import Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

class RiskLevel(str, Enum):
    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"

class TaskType(str, Enum):
    QUERY = "query"
    PROPOSAL = "proposal"
    EXECUTION = "execution"
    PLAYBOOK = "playbook"

class ContextPacket(BaseModel):
    task_id: UUID = Field(default_factory=uuid4)
    goal: str
    user_role: str
    entities: dict[str, Any] = Field(default_factory=dict)
    facts: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    allowed_tools: list[str] = Field(default_factory=list)
    budget_tokens: int = 4000
    expected_output: str = "plain_summary"

class ToolCall(BaseModel):
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)
    risk: RiskLevel = RiskLevel.L0
    requires_confirmation: bool = False

class ExecutionPlan(BaseModel):
    plan_id: UUID = Field(default_factory=uuid4)
    conversation_id: str | None = None
    requested_by_role: str | None = None
    goal: str
    summary: str
    steps: list[ToolCall]
    preconditions: list[str] = Field(default_factory=list)
    expected_outputs: list[str] = Field(default_factory=list)
    rollback_strategy: str = "N/A"

class ToolResult(BaseModel):
    tool: str
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""
    risks: list[str] = Field(default_factory=list)
