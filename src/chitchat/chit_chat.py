from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from domain.message import UserMessage, BotMessage
from domain.state import DialogueState
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from utils.llm import model


class ChitChat:
    async def chat(self,user_message:UserMessage,state:DialogueState):
        prompt_text = load_prompt('chitchat_respond')
        prompt = PromptTemplate.from_template(
            template=prompt_text,
            template_format="jinja2"
        )

        llm = model

        chain = prompt | llm | StrOutputParser()

        result = await chain.ainvoke({
            'history': HistoryBuilder.build(state.shared.sessions[-1].turns),
            'user_message':HistoryBuilder.render_user_message(user_message=user_message)
        })

        return [BotMessage(text=result)]


