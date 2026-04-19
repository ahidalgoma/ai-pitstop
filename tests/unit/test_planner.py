from pitstop_ai_orchestrator.domain.models import ContextPacket, TaskType
from pitstop_ai_orchestrator.services.planner import Planner


def _context(goal: str, **entities) -> ContextPacket:
    return ContextPacket(
        goal=goal,
        user_role="operator",
        entities=entities,
        allowed_tools=[],
    )


def test_planner_selects_preflight_flow() -> None:
    plan = Planner().build_plan(task_type=TaskType.EXECUTION, context=_context("Lanza preflight para este job", job_id="job-1"))

    assert plan is not None
    assert [step.tool for step in plan.steps] == ["jobs.get", "preflight.run"]


def test_planner_selects_routing_flow() -> None:
    plan = Planner().build_plan(task_type=TaskType.EXECUTION, context=_context("Evalua el routing del job", job_id="job-2"))

    assert plan is not None
    assert [step.tool for step in plan.steps] == ["jobs.get", "routing.evaluate"]
    assert plan.steps[1].requires_confirmation is True


def test_planner_selects_split_flow() -> None:
    plan = Planner().build_plan(
        task_type=TaskType.EXECUTION,
        context=_context("Divide este PDF en partes", job_id="job-3", pages_per_split=5),
    )

    assert plan is not None
    assert [step.tool for step in plan.steps] == ["jobs.get", "transformations.split"]
    assert plan.steps[1].args["pages_per_split"] == 5
