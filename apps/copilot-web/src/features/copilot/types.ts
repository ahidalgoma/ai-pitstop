export type RiskLevel = "L0" | "L1" | "L2" | "L3";

export type UserRole = "viewer" | "operator" | "supervisor" | "admin";

export type ToolStep = {
  tool: string;
  args: Record<string, unknown>;
  risk: RiskLevel;
  requires_confirmation: boolean;
};

export type ExecutionPlan = {
  plan_id: string;
  conversation_id?: string | null;
  requested_by_role?: string | null;
  goal: string;
  summary: string;
  steps: ToolStep[];
  preconditions: string[];
  expected_outputs: string[];
  rollback_strategy: string;
};

export type ToolResult = {
  tool: string;
  ok: boolean;
  data: Record<string, unknown>;
  summary: string;
  risks: string[];
};

export type ChatRequest = {
  message: string;
  user_role: UserRole;
  conversation_id?: string;
  context: Record<string, unknown>;
};

export type ChatResponse = {
  conversation_id: string;
  trace_id: string;
  message: string;
  requires_confirmation: boolean;
  facts: string[];
  plan: ExecutionPlan | null;
};

export type PlanConfirmationRequest = {
  approved: boolean;
  approver: string;
  approver_role: UserRole;
  comment?: string;
};

export type PlanExecutionResponse = {
  plan_id: string;
  trace_id: string;
  approved: boolean;
  message: string;
  results: ToolResult[];
  audit_id: string | null;
  extra: Record<string, unknown>;
};

export type TimelineItem =
  | { id: string; type: "user"; title: string; body: string }
  | { id: string; type: "assistant"; title: string; body: string }
  | { id: string; type: "result"; title: string; body: string };
