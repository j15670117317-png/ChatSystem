import asyncio
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass

from config.config import settings
from domain.state import DialogueState
from utils import httpx_client


#封装查询结果
@dataclass
class KnowledgeChunk:
    content:str


class KnowledgeProvider(ABC):
    provider_id:str = ''

    @abstractmethod
    async def run(self,state:DialogueState)->list[KnowledgeChunk]:
        pass

class ApiProductProvider(KnowledgeProvider):
    provider_id = 'api.product'

    async def run(self,state:DialogueState)->list[KnowledgeChunk]:
        focused_object =state.shared.focused_object
        if not focused_object:
            return [KnowledgeChunk(content="请提供商品id",)]

        product_id = focused_object.id

        url = f'{settings.commerce_api_base_url}/products/{product_id}'
        responses = await httpx_client.http_client.get(url)
        data = responses.json().get('data','没有信息')
        result = json.dumps(data,ensure_ascii=False)
        return [KnowledgeChunk(content=result)]

class ApiOrderProvider(KnowledgeProvider):
    provider_id = 'api.order'

    async def run(self,state:DialogueState)->list[KnowledgeChunk]:
        focused_object = state.shared.focused_object
        if not focused_object:
            return [KnowledgeChunk(content="请提供订单id", )]

        order_id = focused_object.id

        url1 = f"{settings.commerce_api_base_url}/orders/{order_id}/status"
        url2 = f"{settings.commerce_api_base_url}/orders/{order_id}/logistics"

        order_info,logistics_info = await asyncio.gather(
            httpx_client.http_client.get(url1),
            httpx_client.http_client.get(url2),
        )

        result = json.dumps({
            "order_info": order_info.json().get("data", "未知"),
            "logistics_info": logistics_info.json().get("data", "未知")
        }, ensure_ascii=False)
        return [KnowledgeChunk(content=result)]