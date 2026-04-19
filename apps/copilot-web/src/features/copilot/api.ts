import type { ChatRequest, ChatResponse, PlanConfirmationRequest, PlanExecutionResponse } from "./types";

type ApiErrorPayload = {
  detail?: string;
  message?: string;
  error?: { message?: string };
};

function createTraceId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }

  return `trace-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

async function parseResponse<T>(response: Response): Promise<T> {
  if (response.ok) {
    return (await response.json()) as T;
  }

  let payload: ApiErrorPayload | null = null;
  try {
    payload = (await response.json()) as ApiErrorPayload;
  } catch {
    payload = null;
  }

  const message =
    payload?.detail ?? payload?.message ?? payload?.error?.message ?? `Request failed with status ${response.status}`;

  throw new Error(message);
}

export async function sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
  const traceId = createTraceId();
  const response = await fetch("/v1/copilot/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Trace-ID": traceId,
    },
    body: JSON.stringify(request),
  });

  return parseResponse<ChatResponse>(response);
}

export async function confirmPlan(
  planId: string,
  request: PlanConfirmationRequest,
): Promise<PlanExecutionResponse> {
  const traceId = createTraceId();
  const response = await fetch(`/v1/copilot/plans/${planId}/confirm`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Trace-ID": traceId,
    },
    body: JSON.stringify(request),
  });

  return parseResponse<PlanExecutionResponse>(response);
}
