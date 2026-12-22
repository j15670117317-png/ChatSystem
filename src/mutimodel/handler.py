import json
from dataclasses import asdict

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

from domain.message import ImageAnalysis
from domain.state import DialogueState
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from task.flow.models import FlowCatalog
from utils.llm import vision_model
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException


class MutiModelHandler:
    async def recognize(self,state:DialogueState,flow_catalog:FlowCatalog,url:str,text:str = '请描述这个图片')->ImageAnalysis:

        history = HistoryBuilder.build(state.shared.sessions[-1].turns)
        slots_json = json.dumps(flow_catalog.slots,default=asdict,ensure_ascii=False)
        task_state_json = json.dumps(asdict(state.tasks))

        prompt_text = load_prompt('image_recognize')

        prompt = PromptTemplate.from_template(template=prompt_text,template_format="jinja2").format(
            history=history,
            slots_json=slots_json,
            task_state_json=task_state_json
        )
        messages = [
                SystemMessage(content=prompt),
                HumanMessage(content=[
                    {
                        "type":"text",
                        "text":text
                    },
                    {
                        "type":"image_url",
                        "image_url":{
                            "url":url
                        }
                    }
                ])
        ]

        raw_result = await vision_model.ainvoke(messages)
        try:
            data = JsonOutputParser().parse(raw_result.content)
        except OutputParserException:
            data = None

        if not isinstance(data, dict):
            data = {'description': raw_result.content, 'slots': {}}

        return ImageAnalysis(
            description=data.get('description') or '',
            slots=data.get('slots') or {}
        )
