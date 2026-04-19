import { useMutation } from "@tanstack/react-query";
import { FormEvent, startTransition, useState } from "react";
import { confirmPlan, sendChatMessage } from "./api";
import type {
  ChatResponse,
  PlanExecutionResponse,
  TimelineItem,
  ToolResult,
  UserRole,
} from "./types";

const ROLE_OPTIONS: UserRole[] = ["viewer", "operator", "supervisor", "admin"];

const QUICK_ACTIONS = [
  {
    id: "failed-jobs",
    label: "Jobs fallidos",
    description: "Diagnostico rapido de errores recientes.",
    message: "Propon una estrategia para los jobs fallidos",
    role: "operator" as UserRole,
    jobId: "job-1001",
    pagesPerSplit: "2",
  },
  {
    id: "preflight",
    label: "Preflight guiado",
    description: "Prepara un preflight sobre el job activo.",
    message: "Lanza preflight para este job",
    role: "operator" as UserRole,
    jobId: "job-1001",
    pagesPerSplit: "2",
  },
  {
    id: "correction",
    label: "Dry-run correccion",
    description: "Probar correccion sin tocar el original.",
    message: "Aplica la correccion al job indicado",
    role: "operator" as UserRole,
    jobId: "job-1001",
    pagesPerSplit: "2",
  },
  {
    id: "routing",
    label: "Explicar routing",
    description: "Evaluar la regla aplicable del job.",
    message: "Evalua el routing del job",
    role: "operator" as UserRole,
    jobId: "job-1002",
    pagesPerSplit: "2",
  },
  {
    id: "split",
    label: "Split asistido",
    description: "Divide el PDF en partes controladas.",
    message: "Divide este PDF en partes",
    role: "supervisor" as UserRole,
    jobId: "job-1003",
    pagesPerSplit: "3",
  },
];

type TurnStatus =
  | "idle"
  | "answered"
  | "awaiting_approval"
  | "approved"
  | "rejected"
  | "executed";

type ConversationTurn = {
  id: string;
  userRole: UserRole;
  prompt: string;
  response: ChatResponse;
  status: TurnStatus;
  execution: PlanExecutionResponse | null;
};

function createContext(jobId: string, pagesPerSplit: string): Record<string, unknown> {
  const context: Record<string, unknown> = {};

  if (jobId.trim()) {
    context.job_id = jobId.trim();
  }

  if (pagesPerSplit.trim()) {
    context.pages_per_split = Number(pagesPerSplit);
  }

  return context;
}

function buildExecutionSummary(response: PlanExecutionResponse): string {
  if (!response.results.length) {
    return response.message;
  }

  return response.results.map((result) => result.summary).join(" | ");
}

function formatToolResult(result: ToolResult): string {
  const data = JSON.stringify(result.data, null, 2);
  return `${result.summary}\n${data}`;
}

function getTurnStatus(response: ChatResponse): TurnStatus {
  if (!response.plan) {
    return "answered";
  }

  return response.requires_confirmation ? "awaiting_approval" : "approved";
}

function getStatusLabel(status: TurnStatus): string {
  switch (status) {
    case "answered":
      return "respuesta";
    case "awaiting_approval":
      return "pendiente";
    case "approved":
      return "aprobado";
    case "rejected":
      return "rechazado";
    case "executed":
      return "ejecutado";
    default:
      return "listo";
  }
}

function getTurnTitle(turn: ConversationTurn): string {
  if (!turn.response.plan) {
    return "Consulta";
  }

  return turn.response.plan.goal;
}

function getResultHighlights(result: ToolResult): string[] {
  const highlights: string[] = [];

  const data = result.data as Record<string, unknown>;

  if (typeof data.status === "string") {
    highlights.push(`Estado: ${data.status}`);
  }

  if (typeof data.job_id === "string") {
    highlights.push(`Job: ${data.job_id}`);
  }

  if (typeof data.matched_rule === "string") {
    highlights.push(`Regla: ${data.matched_rule}`);
  }

  if (Array.isArray(data.output_paths)) {
    highlights.push(`Salidas: ${data.output_paths.length}`);
  }

  if (Array.isArray(data.issues)) {
    highlights.push(`Issues: ${data.issues.length}`);
  }

  if ("dry_run" in data && typeof data.dry_run === "boolean") {
    highlights.push(data.dry_run ? "Modo: dry-run" : "Modo: ejecucion");
  }

  return highlights;
}

export function CopilotPage() {
  const [message, setMessage] = useState("Aplica la correccion al job indicado");
  const [jobId, setJobId] = useState("job-1001");
  const [pagesPerSplit, setPagesPerSplit] = useState("2");
  const [userRole, setUserRole] = useState<UserRole>("operator");
  const [approver, setApprover] = useState("supervisor-demo");
  const [comment, setComment] = useState("Validado para desarrollo");
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);
  const [lastChatResponse, setLastChatResponse] = useState<ChatResponse | null>(null);
  const [lastExecutionResponse, setLastExecutionResponse] = useState<PlanExecutionResponse | null>(null);
  const [timeline, setTimeline] = useState<TimelineItem[]>([]);
  const [turns, setTurns] = useState<ConversationTurn[]>([]);
  const [activeTurnId, setActiveTurnId] = useState<string | null>(null);

  const chatMutation = useMutation({
    mutationFn: sendChatMessage,
    onSuccess: (response, variables) => {
      const turnId = `${response.conversation_id}-${response.trace_id}`;
      const turn: ConversationTurn = {
        id: turnId,
        userRole: variables.user_role,
        prompt: variables.message,
        response,
        status: getTurnStatus(response),
        execution: null,
      };

      setConversationId(response.conversation_id);
      setLastChatResponse(response);
      setLastExecutionResponse(null);
      setActiveTurnId(turnId);

      startTransition(() => {
        setTurns((current) => [...current, turn]);
        setTimeline((current) => [
          ...current,
          {
            id: `${turnId}-user`,
            type: "user",
            title: `${variables.user_role} dice`,
            body: variables.message,
          },
          {
            id: `${turnId}-assistant`,
            type: "assistant",
            title: response.plan ? "Plan generado" : "Respuesta directa",
            body: `${response.message} · trace ${response.trace_id}`,
          },
        ]);
      });
    },
  });

  const confirmMutation = useMutation({
    mutationFn: ({ planId, approved }: { planId: string; approved: boolean }) =>
      confirmPlan(planId, {
        approved,
        approver,
        approver_role: userRole,
        comment: comment.trim() || undefined,
      }),
    onSuccess: (response) => {
      setLastExecutionResponse(response);

      startTransition(() => {
        setTurns((current) =>
          current.map((turn) =>
            turn.response.plan?.plan_id === response.plan_id
              ? {
                  ...turn,
                  status: response.approved ? "executed" : "rejected",
                  execution: response,
                }
              : turn,
          ),
        );
        setTimeline((current) => [
          ...current,
          {
            id: `${response.plan_id}-result-${current.length}`,
            type: "result",
            title: response.approved ? "Resultado de ejecucion" : "Plan rechazado",
            body: `${buildExecutionSummary(response)} · trace ${response.trace_id}`,
          },
        ]);
      });
    },
  });

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    chatMutation.mutate({
      message,
      user_role: userRole,
      conversation_id: conversationId,
      context: createContext(jobId, pagesPerSplit),
    });
  }

  function applyQuickAction(actionId: string) {
    const action = QUICK_ACTIONS.find((item) => item.id === actionId);
    if (!action) {
      return;
    }

    setMessage(action.message);
    setUserRole(action.role);
    setJobId(action.jobId);
    setPagesPerSplit(action.pagesPerSplit);
  }

  const activeTurn = turns.find((turn) => turn.id === activeTurnId) ?? turns.at(-1) ?? null;
  const activeChatResponse = activeTurn?.response ?? lastChatResponse;
  const activeExecution = activeTurn?.execution ?? lastExecutionResponse;
  const activePlan = activeChatResponse?.plan;
  const currentStatus = activeTurn?.status ?? "idle";
  const isBusy = chatMutation.isPending || confirmMutation.isPending;
  const currentError = chatMutation.error?.message ?? confirmMutation.error?.message ?? null;
  const awaitingApprovalCount = turns.filter((turn) => turn.status === "awaiting_approval").length;
  const executedCount = turns.filter((turn) => turn.status === "executed").length;

  return (
    <main className="copilot-shell">
      <section className="hero-panel">
        <p className="eyebrow">Pitstop AI Copilot</p>
        <h1>Consulta, planifica y confirma acciones con trazabilidad.</h1>
        <p className="hero-copy">
          La etapa 1 ya funciona como consola operativa: cada turno conserva su plan, estado, trace y resultado
          para que la conversacion no se reduzca a una sola respuesta efimera.
        </p>
        <div className="hero-stats">
          <div>
            <span className="stat-label">Conversacion</span>
            <strong>{conversationId ?? "nueva sesion"}</strong>
          </div>
          <div>
            <span className="stat-label">Trace actual</span>
            <strong>{activeExecution?.trace_id ?? activeChatResponse?.trace_id ?? "sin traza"}</strong>
          </div>
          <div>
            <span className="stat-label">Estado activo</span>
            <strong>{getStatusLabel(currentStatus)}</strong>
          </div>
          <div>
            <span className="stat-label">Pendientes</span>
            <strong>{awaitingApprovalCount}</strong>
          </div>
          <div>
            <span className="stat-label">Ejecutados</span>
            <strong>{executedCount}</strong>
          </div>
          <div>
            <span className="stat-label">Estado UI</span>
            <strong>{isBusy ? "trabajando" : "listo"}</strong>
          </div>
        </div>
      </section>

      <section className="workspace-grid">
        <form className="panel composer-panel" onSubmit={handleSubmit}>
          <div className="panel-heading">
            <h2>Enviar mensaje</h2>
            <p>Prueba consulta, diagnostico, preflight, routing, split o correccion sobre un mismo hilo.</p>
          </div>

          <section className="quick-actions">
            <span className="card-label">Atajos de operacion</span>
            <div className="quick-action-grid">
              {QUICK_ACTIONS.map((action) => (
                <button
                  key={action.id}
                  type="button"
                  className="quick-action-card"
                  onClick={() => applyQuickAction(action.id)}
                >
                  <strong>{action.label}</strong>
                  <p>{action.description}</p>
                </button>
              ))}
            </div>
          </section>

          <label className="field">
            <span>Mensaje</span>
            <textarea
              rows={5}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Ejemplo: Lanza preflight para este job"
            />
          </label>

          <div className="field-row">
            <label className="field">
              <span>Rol</span>
              <select value={userRole} onChange={(event) => setUserRole(event.target.value as UserRole)}>
                {ROLE_OPTIONS.map((role) => (
                  <option key={role} value={role}>
                    {role}
                  </option>
                ))}
              </select>
            </label>

            <label className="field">
              <span>Job ID</span>
              <input value={jobId} onChange={(event) => setJobId(event.target.value)} placeholder="job-1001" />
            </label>

            <label className="field">
              <span>Pages per split</span>
              <input
                value={pagesPerSplit}
                onChange={(event) => setPagesPerSplit(event.target.value)}
                inputMode="numeric"
                placeholder="2"
              />
            </label>
          </div>

          <div className="field-row">
            <label className="field">
              <span>Aprobador</span>
              <input value={approver} onChange={(event) => setApprover(event.target.value)} placeholder="supervisor-demo" />
            </label>

            <label className="field">
              <span>Comentario</span>
              <input
                value={comment}
                onChange={(event) => setComment(event.target.value)}
                placeholder="Motivo o contexto de aprobacion"
              />
            </label>
          </div>

          <div className="button-row">
            <button type="submit" className="primary-button" disabled={isBusy || !message.trim()}>
              {chatMutation.isPending ? "Consultando..." : "Enviar al copiloto"}
            </button>
          </div>

          {currentError && <p className="error-banner">{currentError}</p>}

          <section className="session-board">
            <div className="board-item">
              <span className="card-label">Turno activo</span>
              <strong>{activeTurn ? getTurnTitle(activeTurn) : "sin actividad"}</strong>
            </div>
            <div className="board-item">
              <span className="card-label">Plan activo</span>
              <strong>{activePlan ? activePlan.plan_id : "sin plan"}</strong>
            </div>
            <div className="board-item">
              <span className="card-label">Ultimo audit</span>
              <strong>{activeExecution?.audit_id ?? "pendiente"}</strong>
            </div>
          </section>
        </form>

        <section className="panel response-panel">
          <div className="panel-heading">
            <h2>Turno seleccionado</h2>
            <p>Vista operativa del turno, con hechos, estado y acciones disponibles.</p>
          </div>

          {activeChatResponse ? (
            <>
              <article className="message-card">
                <span className="card-label">Mensaje</span>
                <p>{activeChatResponse.message}</p>
                <p className="meta-line">Trace ID: {activeChatResponse.trace_id}</p>
              </article>

              <section className="status-strip">
                <article className={`status-tile status-${currentStatus}`}>
                  <span className="card-label">Estado</span>
                  <strong>{getStatusLabel(currentStatus)}</strong>
                </article>
                <article className="status-tile">
                  <span className="card-label">Tipo</span>
                  <strong>{activePlan ? "plan" : "respuesta"}</strong>
                </article>
                <article className="status-tile">
                  <span className="card-label">Steps</span>
                  <strong>{activePlan?.steps.length ?? 0}</strong>
                </article>
                <article className="status-tile">
                  <span className="card-label">Audit</span>
                  <strong>{activeExecution?.audit_id ?? "pendiente"}</strong>
                </article>
              </section>

              <article className="facts-card">
                <span className="card-label">Hechos recuperados</span>
                <ul className="facts-list">
                  {activeChatResponse.facts.map((fact) => (
                    <li key={fact}>{fact}</li>
                  ))}
                </ul>
              </article>

              {activePlan && (
                <article className="plan-card">
                  <div className="plan-header">
                    <div>
                      <span className="card-label">Plan</span>
                      <h3>{activePlan.summary}</h3>
                      <p className="meta-line">Goal: {activePlan.goal}</p>
                    </div>
                    <span className={activeChatResponse.requires_confirmation ? "risk-pill risk-high" : "risk-pill"}>
                      {activeChatResponse.requires_confirmation ? "requiere confirmacion" : "sin confirmacion"}
                    </span>
                  </div>

                  <ol className="step-list">
                    {activePlan.steps.map((step, index) => (
                      <li key={`${step.tool}-${index}`} className="step-item">
                        <div className="step-meta">
                          <strong>{step.tool}</strong>
                          <span className={`risk-pill risk-${step.risk.toLowerCase()}`}>{step.risk}</span>
                        </div>
                        <p>{JSON.stringify(step.args)}</p>
                      </li>
                    ))}
                  </ol>

                  <div className="button-row">
                    <button
                      type="button"
                      className="primary-button"
                      onClick={() => confirmMutation.mutate({ planId: activePlan.plan_id, approved: true })}
                      disabled={confirmMutation.isPending}
                    >
                      {confirmMutation.isPending ? "Procesando..." : "Confirmar plan"}
                    </button>
                    <button
                      type="button"
                      className="secondary-button"
                      onClick={() => confirmMutation.mutate({ planId: activePlan.plan_id, approved: false })}
                      disabled={confirmMutation.isPending}
                    >
                      Rechazar plan
                    </button>
                  </div>
                </article>
              )}
            </>
          ) : (
            <article className="empty-state">
              <p>Envia un mensaje para ver aqui la respuesta del orquestador y el plan sugerido.</p>
            </article>
          )}
        </section>

        <section className="panel timeline-panel">
          <div className="panel-heading">
            <h2>Historial operativo</h2>
            <p>Turnos de la conversacion y timeline de eventos sobre la misma `conversation_id`.</p>
          </div>

          {turns.length ? (
            <div className="turn-list">
              {turns.map((turn, index) => (
                <button
                  key={turn.id}
                  type="button"
                  className={`turn-card ${turn.id === activeTurnId ? "turn-active" : ""}`}
                  onClick={() => setActiveTurnId(turn.id)}
                >
                  <div className="turn-card-top">
                    <span className="turn-index">Turno {index + 1}</span>
                    <span className={`risk-pill risk-${turn.status}`}>{getStatusLabel(turn.status)}</span>
                  </div>
                  <strong>{getTurnTitle(turn)}</strong>
                  <p>{turn.prompt}</p>
                  <span className="meta-line">trace {turn.response.trace_id}</span>
                </button>
              ))}
            </div>
          ) : (
            <article className="empty-state">
              <p>La sesion se empezara a construir en cuanto llegue el primer turno del copiloto.</p>
            </article>
          )}

          {timeline.length ? (
            <div className="timeline-list">
              {timeline.map((item) => (
                <article key={item.id} className={`timeline-card timeline-${item.type}`}>
                  <span className="card-label">{item.title}</span>
                  <p>{item.body}</p>
                </article>
              ))}
            </div>
          ) : null}

          {activeExecution && (
            <article className="result-card">
              <span className="card-label">Resultado</span>
              <h3>{activeExecution.message}</h3>
              <p>Trace ID: {activeExecution.trace_id}</p>
              <p>Audit ID: {activeExecution.audit_id ?? "no disponible"}</p>

              <div className="result-summary-grid">
                {activeExecution.results.map((result) => (
                  <article key={`${result.tool}-${result.summary}-card`} className="result-summary-card">
                    <div className="result-summary-top">
                      <strong>{result.tool}</strong>
                      <span className={result.ok ? "risk-pill risk-executed" : "risk-pill risk-rejected"}>
                        {result.ok ? "ok" : "error"}
                      </span>
                    </div>
                    <p>{result.summary}</p>
                    <ul className="highlight-list">
                      {getResultHighlights(result).map((highlight) => (
                        <li key={`${result.tool}-${highlight}`}>{highlight}</li>
                      ))}
                    </ul>
                  </article>
                ))}
              </div>

              <details className="result-details">
                <summary>Ver payload completo por tool</summary>
                <div className="result-list">
                  {activeExecution.results.map((result) => (
                    <pre key={`${result.tool}-${result.summary}`} className="result-item">
                      {formatToolResult(result)}
                    </pre>
                  ))}
                </div>
              </details>
            </article>
          )}
        </section>
      </section>
    </main>
  );
}
