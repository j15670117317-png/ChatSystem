from task.action.base import Action
from task.action.customer.logistics_tracking import LogisticsTracking
from task.action.customer.query_order_status import QueryOrderAction


class ActionRegister:
    def __init__(self):
        self.actions = {}

    def register(self, action:Action):
        self.actions[action.name] = action

    def get_action(self,name:str):
        print(self.actions)
        return self.actions.get(name)


def register_action(actionRegistry:ActionRegister):
    actionRegistry.register(LogisticsTracking())
    actionRegistry.register(QueryOrderAction())
