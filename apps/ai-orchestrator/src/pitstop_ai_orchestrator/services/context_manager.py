from pitstop_ai_orchestrator.domain.models import ContextPacket, TaskType

class ContextManager:
    DEFAULT_BUDGETS = {
        TaskType.QUERY: 2500,
        TaskType.PROPOSAL: 3500,
        TaskType.EXECUTION: 4000,
        TaskType.PLAYBOOK: 5000,
    }

    def build(self, *, goal: str, user_role: str, task_type: TaskType, entities: dict) -> ContextPacket:
        allowed = ["health.get", "jobs.list", "jobs.get"]
        if task_type in {TaskType.PROPOSAL, TaskType.EXECUTION, TaskType.PLAYBOOK}:
            allowed += ["preflight.run", "corrections.apply", "routing.evaluate", "transformations.split"]
        return ContextPacket(
            goal=goal,
            user_role=user_role,
            entities=entities,
            allowed_tools=allowed,
            budget_tokens=self.DEFAULT_BUDGETS[task_type],
            facts=["Pitstop es el sistema de verdad para jobs y operaciones PDF."],
            constraints=["No ejecutar L3 sin aprobación."],
        )
