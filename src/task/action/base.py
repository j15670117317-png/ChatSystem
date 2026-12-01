from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from domain.state import DialogueState

@dataclass
class ActionBase:
    action_name:str

@dataclass
class ActionResult:
    slots_update:dict[str,Any]
class Action(ABC):
    name = ""

    @abstractmethod
    async def run(self,state:DialogueState):
        pass