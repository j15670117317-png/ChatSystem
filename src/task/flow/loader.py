from pathlib import Path
import yaml

from task.flow.models import FlowSlot, Flow, FlowCatalog
from task.flow.steps import CollectSlotStep, FlowStep


class FlowLoader:
    def load(self,path:Path):
        with open(path,'r',encoding='utf-8') as f:
            files =  yaml.safe_load(f)

        slots = files.get('slots',[])
        flows = files.get('flows',[])

        slots_dict:dict[str,FlowSlot] = self._load_slots(slots)
        flows_dict:dict[str,Flow] = self._load_flows(flows,slots)

        return FlowCatalog(
            slots=slots_dict,
            flows=flows_dict
        )

    def _load_slots(self, slots:dict[str,dict])->dict[str,FlowSlot]:
        return {
            slot_name: FlowSlot(**slot,name=slot_name)
            for slot_name,slot in slots.items()
        }

    def _load_flows(self, flows_data:dict[str,dict],slots:dict[str,FlowSlot])->dict[str,Flow]:
        flows: dict[str,Flow] = {}
        for flow_name,flow_data in flows_data.items():
            flow_slots = [
                slots[step.get('slot_name','')]
                for step in flow_data.get('steps',[])
                if step['type'] == 'collect'
            ]

            flow_steps = [
                FlowStep.from_dict(step_data)
                for step_data in flow_data.get('steps', [])
            ]

            flow = Flow(
                id = flows_data.get('name',''),
                description=flows_data.get('description',''),
                slots=flow_slots,
                steps=flow_steps,
                name=flow_name
            )

            flows[flow_name] = flow
        return flows






if __name__ == '__main__':
    loader = FlowLoader()
    loader.load(Path(__file__).parents[3] / 'flow_config' / 'user_flows.yml')

