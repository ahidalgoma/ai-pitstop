import unicodedata

from pitstop_ai_orchestrator.domain.models import TaskType


class IntentRouter:
    def classify(self, message: str) -> TaskType:
        lowered = self._normalize(message)
        if any(word in lowered for word in ["ejecuta", "aplica", "lanza", "divide", "fusiona"]):
            return TaskType.EXECUTION
        if any(word in lowered for word in ["propon", "propone", "sugiere", "disena", "crea un plan"]):
            return TaskType.PROPOSAL
        return TaskType.QUERY

    def _normalize(self, message: str) -> str:
        lowered = message.lower()
        return "".join(char for char in unicodedata.normalize("NFKD", lowered) if not unicodedata.combining(char))
