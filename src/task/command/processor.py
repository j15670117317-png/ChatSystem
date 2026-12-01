from plan.command import Command, StartFlowCommand, SetSlotsCommand, ResumeTaskCommand, CancelTaskCommand
from domain.state import DialogueState, TaskInstance
from task.flow.models import FlowCatalog
from task.tasklifecycle.models import TaskEvent


class CommandProcessor:
    def run(self,commands:list[Command],
            state:DialogueState,
            flow_catalog:FlowCatalog)->list[TaskEvent]:
        events:list[TaskEvent] = []
        for command in commands:
            event:TaskEvent = self._execute_command(command,state,flow_catalog)
            if event:
                events.append(event)

        return events

    def _execute_command(self, command, state, flow_catalog)->TaskEvent | None:
        if isinstance(command, StartFlowCommand):
            flow_id = command.flow
            flow = flow_catalog.get_flow_by_id(flow_id)

            start_step = flow.get_start_step()

            task = TaskInstance(
                flow_id=flow_id,
                step_id=start_step.id
            )

            event: TaskEvent = state.tasks.start_task(task)
            return event

        if isinstance(command,SetSlotsCommand):
            state.tasks.active.slots.update(command.slots)
            return None
        if isinstance(command, ResumeTaskCommand):
            event: TaskEvent = state.tasks.resume_task(command.task_id)
            return event

        # 取消任务
        # {"command": "cancel_task", "task_id": "<task_id>"}
        if isinstance(command, CancelTaskCommand):
            event: TaskEvent = state.tasks.cancel_task(command.task_id)
            return event

        raise TypeError(f"Unknown command type")
