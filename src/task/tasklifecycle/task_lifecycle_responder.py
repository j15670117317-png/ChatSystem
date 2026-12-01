

from domain.message import BotMessage
from task.flow.models import FlowCatalog
from task.tasklifecycle.models import TaskEvent, TaskStarted, TaskSwitched, TaskResumed, TaskCancelled


class TaskLifecycleResponder:
    def responder(self,events:list[TaskEvent],flow_catalog:FlowCatalog):
        messages:list[BotMessage] = []
        for event in events:
            response:BotMessage = self._execute_task_reponder(event,flow_catalog)
            messages.append(response)
        return messages
    def _execute_task_reponder(self, event:TaskEvent,flow_catalog:FlowCatalog):
        if isinstance(event,TaskStarted):
            flow = flow_catalog.get_flow_by_id(event.task.flow_id)
            return BotMessage(text=f"好的，我开始处理{flow.name}")
        if isinstance(event,TaskSwitched):
            previous_flow = flow_catalog.get_flow_by_id(event.previous.flow_id)
            current_flow = flow_catalog.get_flow_by_id(event.current.flow_id)
            return BotMessage(text=f"好的，我把{previous_flow.name}暂停，开始处理{current_flow.name}")

        if isinstance(event,TaskResumed):
            flow = flow_catalog.get_flow_by_id(event.task.flow_id)
            return BotMessage(text=f"好的，我继续处理{flow.name}")

        if isinstance(event,TaskCancelled):
            flow = flow_catalog.get_flow_by_id(event.task.flow_id)
            return BotMessage(text=f"好的，我取消处理{flow.name}")

        raise ValueError('Unknown task event')
