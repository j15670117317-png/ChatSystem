from dataclasses import field, dataclass


@dataclass
class KnowledgeIntent:
    id: str
    description: str
    provider_ids: list[str] = field(default_factory=list)
    requires_object: str | None = None

KNOWLEDGE_INTENTS = {
    'product_info':KnowledgeIntent(
        id='product_info',description='描述商品详细信息',
        provider_ids=['api.product'],requires_object='product'
    ),
    'order_info':KnowledgeIntent(
        id='order_info',description='描述订单详细信息',
        provider_ids=['api.order'],requires_object='order'
    )
}
