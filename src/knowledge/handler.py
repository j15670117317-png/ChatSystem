from domain.message import BotMessage, UserMessage
from domain.state import DialogueState
from knowledge.intents import KnowledgeIntent, KNOWLEDGE_INTENTS
from knowledge.provider import KnowledgeProvider
from knowledge.register import KnowledgeProviderRegistry
from knowledge.responder import KnowledgeResponder


class KnowledgeHandler:
    def __init__(self,
                 provider_registry:KnowledgeProviderRegistry,
                 knowledge_responder:KnowledgeResponder):

        self.provider_registry = provider_registry
        self.knowledge_responder = knowledge_responder

    async def handle(self,intents:list[str],state:DialogueState, user_message: UserMessage)->list[BotMessage]:
        knowledge_intents:list[KnowledgeIntent] = [KNOWLEDGE_INTENTS[intent] for intent in  intents]
        unique_provider_ids = set()
        for knowledge_intent in knowledge_intents:
            provider_ids = knowledge_intent.provider_ids
            providers:list[KnowledgeProvider] = [self.provider_registry.get(provider_id) for provider_id in provider_ids]
            unique_provider_ids.update(providers)

        unique_provider_ids = list(unique_provider_ids)
        knowledge_chunks =[]
        for provider in unique_provider_ids:
            knowledge_chunks.extend(await provider.run(state))

        response:list[BotMessage] = self.knowledge_responder.responder(state.shared.sessions[-1].turns,user_message,knowledge_chunks)

        return response



