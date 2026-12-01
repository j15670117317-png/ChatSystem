from domain.message import BotMessage
from domain.state import DialogueState
from plan.command import Command
from task.flow.executor import FlowExecutor
from task.flow.models import FlowCatalog
from task.command.processor import CommandProcessor
from task.tasklifecycle.models import TaskEvent
from task.tasklifecycle.task_lifecycle_responder import TaskLifecycleResponder


class TaskHandler:
    def __init__(self,command_processor:CommandProcessor,
                 task_lifecycle_reponder:TaskLifecycleResponder,
                 flow_executor:FlowExecutor):
        self.command_processor = command_processor
        self.task_lifecycle_reponder = task_lifecycle_reponder
        self.flow_executor = flow_executor
    async def handler(self,commands:list[Command],state:DialogueState,flow_catalog:FlowCatalog):
        events:list[TaskEvent] = self.command_processor.run(commands,state,flow_catalog)
        messages:list[BotMessage] = self.task_lifecycle_reponder.responder(events,flow_catalog)
        task_complex_result:list[BotMessage] = await self.flow_executor.run_task(state, flow_catalog)
        messages.extend(task_complex_result)
        return messages

