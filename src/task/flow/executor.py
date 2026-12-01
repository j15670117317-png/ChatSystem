from domain.message import BotMessage
from domain.state import DialogueState
from task.action.base import ActionBase, ActionResult
from task.action.runner import ActionRunner
from task.flow.links import FlowStepLink, ConditionalLink, FallbackLink
from task.flow.models import FlowCatalog
from task.flow.steps import StartFlowStep, FlowStep, ResponseFlowStep, EndFlowStep, CollectSlotStep, ActionFlowStep
from task.response.response_render import ResponseRender


class FlowExecutor:
    def __init__(self,response_render:ResponseRender,action_runner:ActionRunner):
        self.response_render = response_render
        self.action_runner=action_runner
    async def run_task(self,state:DialogueState, flow_catalog:FlowCatalog)->list[BotMessage]:
        messages:list[BotMessage] = []

        for _ in range(100):
            flow = flow_catalog.get_flow_by_id(state.tasks.active.flow_id)

            step = flow.get_step_by_id(state.tasks.active.step_id)

            if isinstance(step,StartFlowStep):
                self._run_next_task(step,state)
                continue
            if isinstance(step,ResponseFlowStep):
                message:BotMessage = await self.response_render.render(step.template,state)
                messages.append(message)
                self._run_next_task(step,state)
                continue
            if isinstance(step,CollectSlotStep):
                isSlots:bool = await self._run_collect_task(step,state,messages)

                if isSlots:
                    self._run_next_task(step,state)
                    continue
                else:
                    return messages

            if isinstance(step,ActionFlowStep):
                action = ActionBase(
                    action_name=step.action
                )

                result:ActionResult = await self.action_runner.run(state,action)

                state.tasks.active.slots.update(result.slots_update)

                self._run_next_task(step,state)
                continue
            if isinstance(step,EndFlowStep):
                state.tasks.active = None
                return messages
        return messages
    def _run_next_task(self, step:FlowStep, state:DialogueState):
        next_step_id = self.get_step_id(step.next,state)
        state.tasks.active.step_id = next_step_id

    def get_step_id(self,next:list[FlowStepLink],state:DialogueState):
        if len(next) == 1:
            return next[0].target

        for link in next:
            if isinstance(link,ConditionalLink):
                if eval(link.condition,{},state.tasks.active.slots):
                    return link.target
                continue
            if isinstance(link,FallbackLink):
                return link.target

    async def _run_collect_task(self,step:CollectSlotStep,state:DialogueState,messages:list[BotMessage])->bool:
        slots = state.tasks.active.slots

        slot_value = slots.get(step.slot_name)

        if not slot_value:
            slot_value = self._run_collect_data_from_object(step,state)

        if not slot_value:
            message = await self.response_render.render(step.template,state)
            messages.append(message)
            return False
        else:
            return True


    def _run_collect_data_from_object(self,step:CollectSlotStep,state:DialogueState):
        if not state.shared.focused_object:
            return None

        if step.slot_name == 'order_number' and state.shared.focused_object.type == 'order':
            return state.shared.focused_object.id

        if step.slot_name == 'product_id' and state.shared.focused_object.type == 'product':
            return state.shared.focused_object.id

        return None




