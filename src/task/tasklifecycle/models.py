from typing import TypeAlias

from pydantic.dataclasses import dataclass


@dataclass
class TaskLifecycle:
    flow_id:str
    task_id:str
@dataclass
class TaskStarted:
    task: TaskLifecycle
@dataclass
class TaskSwitched:
    previous: TaskLifecycle
    current: TaskLifecycle
@dataclass
class TaskResumed:
    task: TaskLifecycle

@dataclass
class TaskCancelled:
    task: TaskLifecycle

TaskEvent: TypeAlias = (
    TaskStarted | TaskSwitched | TaskResumed | TaskCancelled
)
