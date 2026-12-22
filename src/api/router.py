import base64
import binascii
import uuid
from dataclasses import asdict

from fastapi import APIRouter, HTTPException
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
        type=_resolve_type(chat_request),
        object = MessageObject(
            type=chat_request.object.type,
            id=chat_request.object.id,
            title=chat_request.object.title,
            attributes=chat_request.object.attributes,
        ) if chat_request.object else None,
        image_base64 = chat_request.image_base64 if chat_request.image_base64 else None,
        image_mime = chat_request.image_mime if chat_request.image_mime else 'image/jpeg',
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

def _resolve_type(req: ChatRequest) -> MessageType:
    if req.image_base64:
        return MessageType.IMAGE_TEXT if req.text else MessageType.IMAGE
    if req.object:
        return MessageType.OBJECT
    return MessageType.TEXT

@router.post('/api/chat')
async def chat(chat_request: ChatRequest,
         service:DialogueService = Depends(get_dialogue_service)):

    if chat_request.image_base64:
        if len(chat_request.image_base64) > 7_000_000:
            raise HTTPException(413, '图片超过 5MB')
        try:
            base64.b64decode(chat_request.image_base64, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(400, '图片 base64 非法')
    user_message:UserMessage = _chatrequest_to_usermessage(chat_request)

    proceed_result:ProcessResult = await service.run(user_message)

    completed_result = _processresult_to_chatresponse(proceed_result)

    return completed_result