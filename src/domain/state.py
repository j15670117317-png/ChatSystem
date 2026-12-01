import datetime
import time
import uuid
from dataclasses import dataclass, field



from domain.message import UserMessage, BotMessage
from task.tasklifecycle.models import TaskLifecycle, TaskSwitched, TaskEvent, TaskStarted, TaskCancelled


# 一轮对话，一个问题对应一个或者多个回答
@dataclass
class Turn:
    turn_id: str
    # 用户提问
    user_message: UserMessage
    # 客服回复
    bot_message: list[BotMessage]=field(default_factory=list)

# 会话对象
@dataclass
class Session:
    # session的id，区别不同session
    session_id: str
    # session创建时间戳
    started_at: float
    # session最后一次活跃时间
    last_activity_at: float
    # 关闭时间
    closed_at: float | None = None
    # 每个session会话多轮对话
    turns:list[Turn]=field(default_factory=list)

# 对象类型消息
@dataclass
class FocusedObject:
    type:str #  order   product
    id:str
    title:str | None=None
    attributes:dict=field(default_factory=dict)

# 三种能力都有数据：任务流程、知识问答、闲聊
@dataclass
class SharedState:
    # 对象类型消息
    focused_object: FocusedObject | None = None
    # 多个会话数据
    sessions: list[Session] = field(default_factory=list)

    def create_session(self):
        session = Session(
            session_id=str(uuid.uuid4()),
            started_at=time.time(),
            last_activity_at=time.time()
        )
        self.sessions.append(session)



# 某个任务流程步骤相关数据
@dataclass
class TaskInstance:
    # 流程id，对应yaml文件  refund_request
    flow_id: str
    # 步骤id ,比如 start
    step_id: str | None = None
    # 当前任务id
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    # task_id: str | None = None
    # 槽位数据字典  {order_number : a10098765}
    slots: dict= field(default_factory=dict)

    def to_task_lifecycle(self)->TaskLifecycle:
        return TaskLifecycle(
            flow_id=self.flow_id,
            task_id=self.task_id
        )


# 任务流程特有数据，流程步骤数据
@dataclass
class TaskState:
    # 当前正在运行（活跃）的任务
    active: TaskInstance | None = None
    # 中断（暂停）的任务
    paused: list[TaskInstance] = field(default_factory=list)

    def start_task(self, task: TaskInstance) -> TaskEvent:
        if self.active:
            pretask:TaskLifecycle = self.active.to_task_lifecycle()
            self.paused.append(self.active)
            self.active = task
            return TaskSwitched(
                previous=pretask,
                current=task.to_task_lifecycle()
            )
        else:
            self.active = task
            return TaskStarted(
                task=task.to_task_lifecycle()
            )
    def cancel_task(self, task_id: str) -> TaskEvent:
        if self.active.task_id == task_id:
            result = TaskCancelled(
                task=self.active.to_task_lifecycle()
            )
            self.active = None
            return result
        else:
            for task in self.paused:
                if task.task_id == task_id:
                    result = TaskCancelled(
                        task=task.to_task_lifecycle()
                    )
                    self.paused.remove(task)
                    return result
        raise ValueError('取消任务失败')

    def resume_task(self, task_id: str) -> TaskEvent:
        resume_task = None

        for paused in self.paused:
            if paused.task_id == task_id:
                resume_task = paused
                self.paused.remove(paused)

        if resume_task is None:
            raise ValueError('暂停任务列表中没有该待恢复任务')

        if self.active:
            result = TaskSwitched(
                previous=self.active.to_task_lifecycle(),
                current=resume_task.to_task_lifecycle()
            )
            self.paused.append(self.active)
            self.active = resume_task
            return result
        else:
            self.active = resume_task
            return TaskStarted(
                task=resume_task.to_task_lifecycle()
            )






@dataclass
class DialogueState:
    # 用户id
    sender_id: str
    # 三种能力都有数据：任务流程、知识问答、闲聊
    shared: SharedState=field(default_factory=SharedState)
    # 任务流程特有数据，流程步骤数据
    tasks: TaskState=field(default_factory=TaskState)