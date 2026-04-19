from pitstop_ai_orchestrator.domain.models import TaskType
from pitstop_ai_orchestrator.services.intent_router import IntentRouter


def test_classify_execution_message() -> None:
    router = IntentRouter()
    assert router.classify("Aplica la correccion al job 42") is TaskType.EXECUTION


def test_classify_proposal_message_with_accents() -> None:
    router = IntentRouter()
    assert router.classify("Propón una estrategia para el operador") is TaskType.PROPOSAL


def test_classify_proposal_message_without_accents() -> None:
    router = IntentRouter()
    assert router.classify("Disena un plan para los jobs fallidos") is TaskType.PROPOSAL
