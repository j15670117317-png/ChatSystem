from langchain_openai import ChatOpenAI
from openai import AsyncOpenAI

from config.config import settings

model = ChatOpenAI(
    base_url=settings.base_url,
    api_key=settings.api_key,
    model=settings.chat_model
)

vision_model = ChatOpenAI(
    base_url=settings.base_url,
    api_key=settings.api_key,
    model=settings.vision_model
)