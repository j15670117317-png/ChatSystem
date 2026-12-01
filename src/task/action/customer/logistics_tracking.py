from config.config import settings
from domain.state import DialogueState
from task.action.base import Action, ActionResult
from utils import httpx_client


class LogisticsTracking(Action):
    name = "action_lookup_logistics"
    async def run(self, state: DialogueState)->ActionResult:

        order_number = state.tasks.active.slots.get('order_number','unknow')
        response = await httpx_client.http_client.get(f"{settings.commerce_api_base_url}/orders/{order_number}/logistics")
        data = response.json().get('data')
        logistics_company = data.get('logistics_company')
        tracking_number = data.get('tracking_number')
        logistics_status = data.get('status')

        return ActionResult(
            slots_update = {"logistics_company": logistics_company,
            "tracking_number": tracking_number,
            "logistics_status": logistics_status
            }
        )
