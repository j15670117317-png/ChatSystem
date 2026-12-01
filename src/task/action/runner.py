from domain.state import DialogueState
from task.action.base import ActionBase, Action
from task.action.register import ActionRegister


class ActionRunner:
    def __init__(self,action_register:ActionRegister):
        self.action_register = action_register
    async def run(self,state:DialogueState,action:ActionBase):
        action_name = action.action_name

        action:Action = self.action_register.get_action(action_name)

        return await action.run(state)




