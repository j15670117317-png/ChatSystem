"""
这个模块 service层，业务逻辑层，推进业务实现
首先，调用repository层 操作数据库
其次，调用engine层，处理消息
"""
from domain.state import DialogueState
from engine.dialogue_engine import DialogueEngine
from repository.dialogue_repository import DialogueRepository
from domain.message import UserMessage, ProcessResult


class DialogueService:

    def __init__(self,repository:DialogueRepository,engine:DialogueEngine):

        self.repository = repository

        self.engine = engine
    async def run(self,user_info:UserMessage)->ProcessResult:
        state: DialogueState = await self.repository.load(user_info.sender_id)

        process_result:ProcessResult = await self.engine.process_message(user_info,state)

        await self.repository.save(state)
        return process_result
