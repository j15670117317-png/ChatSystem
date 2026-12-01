import uuid
from dataclasses import asdict

from fastapi import APIRouter
from fastapi.params import Depends

from api.depends import get_dialogue_service
from api.schemas import ChatRequest, ChatResponse, ChatMessage, ChatObject
from domain.message import UserMessage, ProcessResult, MessageType, MessageObject
from service.dialogue_service import DialogueService

router = APIRouter()


def _chatrequest_to_usermessage(chat_request:ChatRequest)->UserMessage:
    return UserMessage(
        sender_id=chat_request.sender_id,
        message_id=chat_request.message_id if chat_request.message_id else str(uuid.uuid4()),
        text=chat_request.text,
        type=MessageType.TEXT if chat_request.text else MessageType.OBJECT,
        object = MessageObject(
            type=chat_request.object.type,
            id=chat_request.object.id,
            title=chat_request.object.title,
            attributes=chat_request.object.attributes,
        ) if chat_request.object else None
    )


def _processresult_to_chatresponse(proceed_result:ProcessResult)->ChatResponse:
    return ChatResponse(
        sender_id=proceed_result.sender_id,
        message_id=proceed_result.message_id,
        messages=[
            ChatMessage(
                text=bot_message.text if bot_message else None,
                object=ChatObject(
                    **asdict(bot_message.object)
                ) if bot_message.object else None,
            )
            for bot_message in proceed_result.messages
        ]
    )


@router.post('/api/chat')
async def chat(chat_request: ChatRequest,
         service:DialogueService = Depends(get_dialogue_service)):

    user_message:UserMessage = _chatrequest_to_usermessage(chat_request)

    proceed_result:ProcessResult = await service.run(user_message)

    completed_result = _processresult_to_chatresponse(proceed_result)

    return completed_result