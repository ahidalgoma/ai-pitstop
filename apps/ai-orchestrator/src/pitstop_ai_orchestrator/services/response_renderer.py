from pitstop_ai_orchestrator.domain.models import ExecutionPlan, ToolResult

class ResponseRenderer:
    def render_query(self, message: str) -> str:
        return f"Consulta recibida: {message}"

    def render_plan_message(self, plan: ExecutionPlan, requires_confirmation: bool) -> str:
        suffix = "Requiere confirmación." if requires_confirmation else "Puede ejecutarse."
        return f"Plan generado: {plan.summary} {suffix}"

    def render_execution_message(self, results: list[ToolResult]) -> str:
        if not results:
            return "Plan ejecutado sin resultados."
        return "Plan ejecutado. " + " | ".join(result.summary for result in results)
