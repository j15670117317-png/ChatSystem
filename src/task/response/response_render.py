from jinja2 import Template

from domain.message import BotMessage
from domain.state import DialogueState
from task.response.models import ResponseTemplate, ResponseMode


class ResponseRender:
    # jinja2
    async def render(self,template:ResponseTemplate,
                     state:DialogueState)->BotMessage:
        if template.mode == ResponseMode.STATIC:
            # 创建Template对象
            template = Template(template.text)
            # 调用Template对象方法
            render_text = template.render(slots=state.tasks.active.slots)
            return BotMessage(text=render_text)

        if template.mode == ResponseMode.REPHRASE:
            pass
        else:
            pass