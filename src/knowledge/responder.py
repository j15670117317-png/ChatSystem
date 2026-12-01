from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from domain.message import UserMessage, BotMessage
from domain.state import Turn
from knowledge.provider import KnowledgeChunk
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from utils.llm import model


class KnowledgeResponder:
    def responder(self,turns:list[Turn],user_message:UserMessage,knowledge:list[KnowledgeChunk]):
        prompt_text = load_prompt('knowledge_respond')
        prompt = PromptTemplate.from_template(prompt_text, template_format='jinja2')

        llm = model

        chain = prompt | llm | StrOutputParser()

        result =  chain.invoke({
            'knowledge_content':'\n\n'.join([chunk.content for chunk in knowledge]),
            'history':HistoryBuilder.build(turns),
            'user_message':HistoryBuilder.render_user_message(user_message)
        })

        return [BotMessage(text=result)]
