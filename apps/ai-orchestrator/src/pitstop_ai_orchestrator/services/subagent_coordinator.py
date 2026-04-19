from pitstop_ai_orchestrator.domain.models import TaskType

class SubagentCoordinator:
    def recommend_topology(self, task_type: TaskType) -> list[str]:
        if task_type == TaskType.QUERY:
            return ["intent", "context", "summarizer"]
        if task_type == TaskType.PROPOSAL:
            return ["intent", "context", "planner", "safety", "summarizer"]
        return ["intent", "context", "planner", "safety", "executor", "summarizer"]

    def should_split(self, domains: int, estimated_steps: int) -> bool:
        return domains > 1 or estimated_steps > 3
