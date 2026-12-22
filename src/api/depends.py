from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from chitchat.chit_chat import ChitChat
from clarify.clarify_response import ResponseClarify
from engine.dialogue_engine import DialogueEngine
from knowledge.handler import KnowledgeHandler
from knowledge.provider import ApiProductProvider
from knowledge.register import KnowledgeProviderRegistry
from knowledge.responder import KnowledgeResponder
from mutimodel.handler import MutiModelHandler
from plan.turn_plan_validator import ValidateAnalysis
from plan.turn_planner import AnalysisAndPlan
from repository.dialogue_repository import DialogueRepository
from service.dialogue_service import DialogueService
from task.action.register import ActionRegister, register_action
from task.action.runner import ActionRunner
from task.command.processor import CommandProcessor
from task.flow.executor import FlowExecutor
from task.handler import TaskHandler
from task.response.response_render import ResponseRender
from task.tasklifecycle.task_lifecycle_responder import TaskLifecycleResponder
from utils import database

registry:ActionRegister= ActionRegister()
# 下面这个方法 把action完成注册
register_action(registry)
async def get_session():
    async with database.session_factory() as session:
        yield session

def get_turn_planner():
    return AnalysisAndPlan()

def get_turn_plan_validator():
    return ValidateAnalysis()

def get_command_processor():
    return CommandProcessor()
def get_clarify_handler():
    return ResponseClarify()

def get_chitchat_handler():
    return ChitChat()
def get_knowledge_handler():
    return KnowledgeHandler(
        provider_registry=KnowledgeProviderRegistry(
            [ApiProductProvider()]
        ),
        knowledge_responder= KnowledgeResponder()
    )
def get_task_lifecycle_reponder():
    return TaskLifecycleResponder()
def get_handler(command_processor:CommandProcessor = Depends(get_command_processor),
                task_lifecycle_reponder:TaskLifecycleResponder = Depends(get_task_lifecycle_reponder)):
    return TaskHandler(command_processor=command_processor,
                       task_lifecycle_reponder=task_lifecycle_reponder,
                       flow_executor=FlowExecutor(
                           response_render=ResponseRender(),
                            action_runner=ActionRunner(
                                action_register=registry
                            )
                       ))
def get_muti_model_handler():
    return MutiModelHandler()

def get_dialogue_engine(turn_planner:AnalysisAndPlan=Depends(get_turn_planner),
                        turn_plan_validator:ValidateAnalysis=Depends(get_turn_plan_validator),
                        task_handler:TaskHandler=Depends(get_handler),
                        clarify_handler:ResponseClarify = Depends(get_clarify_handler),
                        chitchat_handler:ChitChat = Depends(get_chitchat_handler),
                        knowledge_handler:KnowledgeHandler = Depends(get_knowledge_handler),
                        muti_model_handler:MutiModelHandler = Depends(get_muti_model_handler)):

    return DialogueEngine(
        turn_planner=turn_planner,
        turn_plan_validator=turn_plan_validator,
        task_handler=task_handler,
        clarify_handler=clarify_handler,
        chitchat_handler=chitchat_handler,
        knowledge_handler=knowledge_handler,
        muti_model_handler=muti_model_handler
    )

def get_dialogue_repository(session:AsyncSession=Depends(get_session)):

    return DialogueRepository(session=session)

def get_dialogue_service(
        repository:DialogueRepository=Depends(get_dialogue_repository),
        engine:DialogueEngine=Depends(get_dialogue_engine))->DialogueService:
    return DialogueService(
        repository=repository,
        engine=engine
    )
