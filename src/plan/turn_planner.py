"""
提示词需要数据:
flows_json
knowledge_intents_json
task_state_json
focused_object_json
conversation_history
user_message
"""
import json
from dataclasses import asdict

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate

from domain.state import DialogueState
from domain.message import UserMessage
from knowledge.intents import KNOWLEDGE_INTENTS
from plan.models import TurnPlan
from prompts import loader,history_builder
from task.flow.models import FlowCatalog
from utils.llm import model


class AnalysisAndPlan:
    async def plan(self,user_message:UserMessage,state:DialogueState,flowcatalog:FlowCatalog):
        prompt_text = loader.load_prompt('turn_plan')
        prompt = PromptTemplate.from_template(
            prompt_text,
            template_format="jinja2"
        )

        chain = prompt | model | JsonOutputParser()

        focused_object_json = json.dumps(asdict(state.shared.focused_object) if state.shared.focused_object else None)

        flows = {
            flow_name:{
                'id':flow.id,
                'name':flow.name,
                'description':flow.description
            }
            for flow_name,flow in flowcatalog.flows.items()
        }
        flows_json = json.dumps(flows)
        task_state_json = json.dumps(asdict(state.tasks))
        knowledge_intents = json.dumps(
            [
                {
                    'id':intent.id,
                    'description':intent.description
                }
                for intent in KNOWLEDGE_INTENTS.values()
            ]
        )
        result = await chain.ainvoke({
            "flows_json": flows_json,
            "knowledge_intents_json": knowledge_intents,
            "task_state_json": task_state_json,
            "focused_object_json": focused_object_json,
            "conversation_history": history_builder.HistoryBuilder.build(state.shared.sessions[-1].turns),
            "user_message": history_builder.HistoryBuilder.render_user_message(user_message)
        })
        return TurnPlan.from_dict(result)