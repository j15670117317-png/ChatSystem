from knowledge.provider import KnowledgeProvider


class KnowledgeProviderRegistry:
    def __init__(self,providers:list[KnowledgeProvider]):
        self._providers_dict = {
            provider.provider_id: provider
            for provider in providers
        }

    def get(self, provider_id: str):
        return self._providers_dict.get(provider_id,'没有对应provider')
