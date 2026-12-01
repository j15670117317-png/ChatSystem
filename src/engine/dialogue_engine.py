import time
import uuid
from dataclasses import asdict
from pathlib import Path

from chitchat.chit_chat import ChitChat
from clarify.clarify_response import ResponseClarify
from domain.message import ProcessResult, UserMessage, MessageType, BotMessage
from domain.state import DialogueState,  Turn, FocusedObject
from knowledge.handler import KnowledgeHandler
from plan.command import  SetSlotsCommand
from plan.models import TurnPlan, TurnPlanValidationResult, ClarifyReason
from plan.turn_plan_validator import ValidateAnalysis
from task.flow.loader import FlowLoader
from task.flow.models import Flow
from task.flow.steps import CollectSlotStep
from task.handler import TaskHandler
from plan.turn_planner import AnalysisAndPlan


class DialogueEngine:
    def __init__(self,turn_planner:AnalysisAndPlan,
                 turn_plan_validator:ValidateAnalysis,
                 task_handler:TaskHandler,
                 clarify_handler:ResponseClarify,
                 knowledge_handler:KnowledgeHandler,
                 chitchat_handler:ChitChat):
        self.turn_planner = turn_planner
        self.turn_plan_validator = turn_plan_validator
        self.task_handler = task_handler
        self.clarify_handler = clarify_handler
        self.knowledge_handler = knowledge_handler
        self.chitchat_handler = chitchat_handler
    async def process_message(self,user_message:UserMessage,state:DialogueState) -> ProcessResult:
        #第一步准备当前session
        self._load_session(state)
        #第二步判断当前消息类型，文本或者对象类型
        if user_message.type == MessageType.TEXT:
            message:list[BotMessage] = await self._execute_text(user_message, state)
        else:
            message:list[BotMessage] = await self._execute_object(user_message, state)

        turn = Turn(
            turn_id=str(uuid.uuid4()),
            user_message=user_message,
            bot_message=message
        )
        state.shared.sessions[-1].turns.append(turn)
        return ProcessResult(
            sender_id=user_message.sender_id,
            message_id=user_message.message_id,
            messages=message
        )


    def _load_session(self,state:DialogueState) -> None:
        session = state.shared.sessions
        if not session:
            state.shared.create_session()

        session = session[-1]
        now = time.time()

        if now - session.last_activity_at > 60 * 60:
            state.shared.create_session()

        else:
            session.last_activity_at = now

    async def _execute_text(self, user_message, state)->list[BotMessage]:
        path = Path(__file__).parents[2] / 'flow_config' / 'user_flows.yml'
        flow_catalog = FlowLoader().load(path)

        turn_plan:TurnPlan = await self.turn_planner.plan(user_message, state, flow_catalog)

        validate_result:TurnPlanValidationResult = self.turn_plan_validator.validator(turn_plan,flow_catalog,state)

        if not validate_result.valid:
            result:list[BotMessage] = self.clarify_handler.clarify(user_message,state,validate_result.reason)
            return result

        if turn_plan.task:
            messages:list[BotMessage]=await self.task_handler.handler(turn_plan.task.commands,state,flow_catalog)
            return messages

        if turn_plan.knowledge:
            messages:list[BotMessage] = await self.knowledge_handler.handle(turn_plan.knowledge.intents,state,user_message)
            return messages

        if turn_plan.chitchat:
            messages:list[BotMessage] = await self.chitchat_handler.chat(user_message,state)
            return messages

        return [BotMessage(text='运行错误')]

    async def _execute_object(self, user_message:UserMessage, state:DialogueState)->list[BotMessage]:
        state.shared.focused_object = FocusedObject(
            **asdict(user_message.object)
        )

        flow_catalog = FlowLoader().load(Path(__file__).parents[2] / 'flow_config' / 'user_flows.yml')

        is_slot:bool = self._can_fill_slot(state,flow_catalog)
        if is_slot:
            slots = {}
            if user_message.object.type=='order':
                slots.update({'order_number':user_message.object.id})
            if user_message.object.type == 'product':
                slots.update({'product_id':user_message.object.id})

            command = SetSlotsCommand(
                command='set_slots',
                slots=slots
            )

            return await self.task_handler.handler([command],state,flow_catalog)
        else:
            return self.clarify_handler.clarify(user_message,state,ClarifyReason.OBJECT_REQUIRES_INTENT)


    def _can_fill_slot(self, state, flow_catalog)->bool:
        if not state.tasks.active:
            return False

        flow:Flow = flow_catalog.get_flow_by_id(state.tasks.active.flow_id)

        step_id:str = state.tasks.active.step_id

        step = flow.get_step_by_id(step_id)

        if isinstance(step,CollectSlotStep):

            if state.shared.focused_object.type == 'order' and step.slot_name == 'order_number':
                return True
            if state.shared.focused_object.type == 'product' and step.slot_name == 'product_id':
                return True

        return False
