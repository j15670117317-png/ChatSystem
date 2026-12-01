import json

from config.config import settings
from domain.state import DialogueState
from task.action.base import Action, ActionResult
from utils import httpx_client

class QueryOrderAction(Action):
    name='action_lookup_order_status'

    async def run(self,state:DialogueState):
        order_number = state.tasks.active.slots.get('order_number')

        url = f"{settings.commerce_api_base_url}/orders/{order_number}/status"

        response = await httpx_client.http_client.get(url)
        result = response.json().get('data')

        return ActionResult(
            slots_update={
                'order_status': result.get('status'),
                "order_summary": result.get("status_desc", "未知")
            }
        )