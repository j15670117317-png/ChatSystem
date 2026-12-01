import asyncio

from pydantic import TypeAdapter
from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from repository.orm.dialogue_state import DialogueStateRecord
from domain.state import DialogueState

json_convertor = TypeAdapter(DialogueState)

class DialogueRepository:
    def __init__(self,session:AsyncSession):
        self.session = session

    async def load(self,sender_id:str):
        sql = select(DialogueStateRecord).where(DialogueStateRecord.sender_id == sender_id)
        result = await self.session.execute(sql)
        result = result.fetchone()
        if result:
            record = json_convertor.validate_json(result[0].state_json)
            return record
        else:
            return DialogueState(
                sender_id=sender_id
            )

    async def save(self, state:DialogueState):
        state_json = json_convertor.dump_json(state).decode('utf-8')
        sql = insert(DialogueStateRecord).values(sender_id=state.sender_id,state_json=state_json)
        on_duplicate_key = sql.on_duplicate_key_update(state_json = state_json)
        await self.session.execute(on_duplicate_key)
        await self.session.commit()


