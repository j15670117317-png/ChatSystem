from dataclasses import dataclass, field, Field
from enum import Enum
from typing import Literal, Any


# 对象类型消息
@dataclass
class MessageObject:
    type: str # order  product
    id: str
    title: str | None = None
    # 因为@dataclass，dict类型属性每次不会创建新数据，使用旧数据
    attributes: dict = field(default_factory=dict)


# 枚举
class MessageType(Enum):
    TEXT = "text"
    OBJECT = "object"
    #新增图片、图文消息
    IMAGE = "image"
    IMAGE_TEXT = "image_text"
@dataclass
class ImageAnalysis:

    # 图片内容描述
    description: str

    # 从图片中提取的候选槽位
    slots: dict[str, Any] = field(default_factory=dict)

# 用户输入信息
@dataclass
class UserMessage:
    sender_id: str
    message_id: str
    # 消息类型： 文本 和 对象
    type: MessageType
    text: str | None = None
    object: MessageObject | None = None
    image_base64: str | None = None
    image_mime: str = 'image/jpeg'
    image_description: str | None = None

# 客服回复信息
@dataclass
class BotMessage:
    text: str | None = None
    object: MessageObject | None = None

# service方法返回类型
@dataclass
class ProcessResult:
    sender_id: str
    message_id: str
    messages: list[BotMessage]
