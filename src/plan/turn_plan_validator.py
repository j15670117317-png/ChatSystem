from domain.state import DialogueState
from knowledge.intents import KNOWLEDGE_INTENTS
from plan.command import StartFlowCommand, CancelTaskCommand, ResumeTaskCommand
from plan.models import TurnPlan, TurnPlanValidationResult, ClarifyReason
from task.flow.models import FlowCatalog


class ValidateAnalysis:
    def validator(self,turn_plan:TurnPlan,
                 flow_catalog:FlowCatalog,
                 state:DialogueState)->TurnPlanValidationResult:
        active_stack = []
        if turn_plan.task:
            active_stack.append("task")
        if turn_plan.knowledge:
            active_stack.append("knowledge")
        if turn_plan.chitchat:
            active_stack.append("chitchat")

        if len(active_stack) < 1:
            return TurnPlanValidationResult(
                valid=False,
                reason=ClarifyReason.MISSING_TRACK
            )
        if len(active_stack) > 1:
            return TurnPlanValidationResult(
                valid=False,
                reason=ClarifyReason.MULTIPLE_TRACKS
            )

        turn = active_stack[0]

        if turn == "task":
            return self._validate_task(turn_plan, flow_catalog, state)
        elif turn == "knowledge":
            return self._validate_knowledge(turn_plan.knowledge.intents)

        return TurnPlanValidationResult(
            valid=True,
            reason=None
        )

    def _validate_task(self,turn_plan:TurnPlan,
                 flow_catalog:FlowCatalog,
                 state:DialogueState)->TurnPlanValidationResult:
        task = turn_plan.task
        for command in task.commands:
            if isinstance(command, StartFlowCommand):
                if command.flow not in flow_catalog.flows:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )

            if isinstance(command,CancelTaskCommand):
                all_task_id = [
                    paused_task.task_id
                    for paused_task in state.tasks.paused
                ]
                if state.tasks.active:
                    all_task_id.append(state.tasks.active.task_id)

                if command.task_id not in all_task_id:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )
            if isinstance(command,ResumeTaskCommand):
                all_task_id = [
                    paused_task.task_id
                    for paused_task in state.tasks.paused
                ]
                if command.task_id not in all_task_id:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )
        return TurnPlanValidationResult(
            valid=True,
            reason=None
        )

    def _validate_knowledge(self,intents:list[str])->TurnPlanValidationResult:
        for intent in intents:
            if intent not in KNOWLEDGE_INTENTS:
                return TurnPlanValidationResult(
                    valid=False,
                    reason=ClarifyReason.UNKNOWN_KNOWLEDGE_INTENT
                )
        return TurnPlanValidationResult(
            valid=True,
            reason=None
        )
