import unicodedata

from pitstop_ai_orchestrator.domain.models import ContextPacket, ExecutionPlan, RiskLevel, TaskType, ToolCall


class Planner:
    def build_plan(self, *, task_type: TaskType, context: ContextPacket) -> ExecutionPlan | None:
        if task_type == TaskType.QUERY:
            return None
        if task_type == TaskType.PROPOSAL:
            return ExecutionPlan(
                goal=context.goal,
                summary="Generar propuesta sin efectos laterales.",
                steps=[ToolCall(tool="jobs.list", args={"status": "FAILED", "limit": 20}, risk=RiskLevel.L0)],
                expected_outputs=["summary", "proposal"],
            )

        return self._build_execution_plan(context)

    def _build_execution_plan(self, context: ContextPacket) -> ExecutionPlan:
        goal = self._normalize(context.goal)
        job_id = context.entities.get("job_id")

        if "preflight" in goal:
            return ExecutionPlan(
                goal=context.goal,
                summary="Ejecucion asistida de preflight sobre un job.",
                steps=[
                    ToolCall(tool="jobs.get", args={"job_id": job_id}, risk=RiskLevel.L0),
                    ToolCall(tool="preflight.run", args={"job_id": job_id}, risk=RiskLevel.L1),
                ],
                preconditions=["El job_id debe existir para ejecutar preflight."],
                expected_outputs=["job", "preflight_result"],
            )

        if "route" in goal or "routing" in goal or "enruta" in goal:
            return ExecutionPlan(
                goal=context.goal,
                summary="Evaluacion asistida de routing sobre un job.",
                steps=[
                    ToolCall(tool="jobs.get", args={"job_id": job_id}, risk=RiskLevel.L0),
                    ToolCall(tool="routing.evaluate", args={"job_id": job_id}, risk=RiskLevel.L1, requires_confirmation=True),
                ],
                preconditions=["El job_id debe existir para evaluar routing."],
                expected_outputs=["job", "routing_result"],
            )

        if "split" in goal or "divide" in goal or "part" in goal:
            split_args = {"job_id": job_id, "pages_per_split": context.entities.get("pages_per_split", 2)}
            return ExecutionPlan(
                goal=context.goal,
                summary="Ejecucion asistida de split sobre un job.",
                steps=[
                    ToolCall(tool="jobs.get", args={"job_id": job_id}, risk=RiskLevel.L0),
                    ToolCall(tool="transformations.split", args=split_args, risk=RiskLevel.L2, requires_confirmation=True),
                ],
                preconditions=["El job_id debe existir para dividir el PDF."],
                expected_outputs=["job", "split_outputs"],
            )

        return ExecutionPlan(
            goal=context.goal,
            summary="Ejecucion asistida con lectura previa y aprobacion.",
            steps=[
                ToolCall(tool="jobs.list", args={"limit": 10}, risk=RiskLevel.L0),
                ToolCall(tool="corrections.apply", args={"job_id": job_id, "dry_run": True}, risk=RiskLevel.L2, requires_confirmation=True),
            ],
            preconditions=["El job_id debe existir si la accion opera sobre un job."],
            expected_outputs=["tool_results", "human_summary"],
        )

    def _normalize(self, message: str) -> str:
        lowered = message.lower()
        return "".join(char for char in unicodedata.normalize("NFKD", lowered) if not unicodedata.combining(char))
