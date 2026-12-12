# 电商小二 · 多轮客服决策引擎

用户先问「我的快递到哪了？」，再点选一张订单卡片。系统需要记住上一轮在等什么，判断卡片能否补齐订单号，随后查询物流并组织回复。这个项目用 **LLM 生成单轮计划，用 Python 校验计划和执行流程**，将跨轮状态保存在 MySQL 中。

[对话入口](src/api/router.py) · [决策引擎](src/engine/dialogue_engine.py) · [业务流程](flow_config/user_flows.yml) · [本地运行](#本地运行)

## 一次请求如何执行

```mermaid
flowchart TD
    A["POST /api/chat"] --> B["DialogueService 按 sender_id 加载状态"]
    B --> C{"消息类型"}
    C -->|文本| D["生成 TurnPlan"]
    D --> E{"校验计划"}
    E -->|无效| F["追问澄清"]
    E -->|任务| G["处理命令并执行 YAML 流程"]
    E -->|知识| H["查询商品信息并生成回答"]
    E -->|闲聊| I["闲聊回复"]
    C -->|对象| J{"能补齐当前槽位吗"}
    J -->|能| G
    J -->|不能| F
    F --> K["保存状态并返回消息列表"]
    G --> K
    H --> K
    I --> K
```

以 `logistics_tracking` 为例，流程先收集 `order_number`，再调用 `action_lookup_logistics`。动作把承运商、运单号和物流状态写入槽位，回复模板从槽位取值。修改追问措辞可以直接编辑 YAML，新增业务动作还需要实现并[注册对应的 Python 类](src/task/action/register.py)。

| 场景 | 当前实现 | 外部依赖或限制 |
| --- | --- | --- |
| 订单状态、物流跟踪 | 收集订单号、调用业务接口、渲染回复 | 需要可用的电商 API |
| 商品问答 | 根据商品上下文获取资料，再生成回答 | [默认依赖装配](src/api/depends.py)只注册了商品知识提供器 |
| 订单卡片、商品卡片 | 记录当前关注对象，匹配等待中的槽位 | 接收结构化对象，未接入图片识别 |
| 退款申请、转人工 | 退款流程收集订单号和原因，两个流程均返回模板文案 | 尚未创建退款单或接入人工坐席 |
| 相似商品推荐 | YAML 已定义流程 | 推荐动作尚未注册 |

## 本地运行

使用 Python 3.12+、uv 和 MySQL。以下命令均在仓库根目录执行。

```bash
uv sync --frozen
```

在根目录新建 `.env`，按[配置定义](src/config/config.py)填写。示例中的服务地址和账号均需替换，请勿提交真实凭据。

```dotenv
API_KEY=replace_me
BASE_URL=https://model.example.com/v1
CHAT_MODEL=your_chat_model
EMBEDDING_MODEL=your_embedding_model
DATABASE_URL=mysql+aiomysql://app:replace_me@127.0.0.1:3306/chat_system
COMMERCE_API_BASE_URL=https://commerce.example.com
```

在连接串指定的数据库中执行以下 SQL。应用启动时会初始化连接池，需提前建立[状态表](src/repository/orm/dialogue_state.py)。

```sql
CREATE TABLE IF NOT EXISTS dialogue_states (
    sender_id VARCHAR(25) PRIMARY KEY,
    state_json TEXT NOT NULL
) CHARACTER SET utf8mb4;
```

启动开发服务并打开 [Swagger UI](http://127.0.0.1:18082/docs)。

```bash
uv run --frozen uvicorn api.app:app --app-dir src --host 127.0.0.1 --port 18082
```

### 用两轮请求验证物流查询

在另一个终端依次执行。第一轮使用新的 `sender_id`，确认回复要求补充订单号后，再用同一标识发送订单卡片。请将 `DEMO-1001` 换成测试环境中的订单号。

```bash
curl -sS http://127.0.0.1:18082/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"sender_id":"demo-01","text":"帮我查一下物流"}'

curl -sS http://127.0.0.1:18082/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"sender_id":"demo-01","object":{"type":"order","id":"DEMO-1001"}}'
```

响应包含 `sender_id`、`message_id` 和 `messages` 数组。请求未提供 `message_id` 时由服务生成。非空 `text` 优先走文本分支，验证卡片时只传 `object`。如果当前没有匹配的待填槽位，系统会追问用户意图。

### 电商 API 对接

以下路径均相对于 `COMMERCE_API_BASE_URL`，由外部服务提供。

| GET 路径 | 消费方与返回字段 |
| --- | --- |
| `/orders/{order_number}/status` | [订单动作](src/task/action/customer/query_order_status.py)读取 `data.status` 和 `data.status_desc` |
| `/orders/{order_number}/logistics` | [物流动作](src/task/action/customer/logistics_tracking.py)读取 `data.logistics_company`、`data.tracking_number` 和 `data.status` |
| `/products/{product_id}` | [商品知识提供器](src/knowledge/provider.py)获取商品资料 |

## 开发导航

- **判断为什么走错分支**，先对照[规划提示词](src/prompts/jinja2/turn_plan.jinja2)、[规划器](src/plan/turn_planner.py)和[校验器](src/plan/turn_plan_validator.py)。
- **排查多轮对话丢失上下文**，检查 [DialogueState](src/domain/state.py) 和[状态读写](src/repository/dialogue_repository.py)，确认两次请求使用同一个 `sender_id`。
- **扩展任务流程**，从[流程加载器](src/task/flow/loader.py)、[命令处理器](src/task/command/processor.py)和[执行器](src/task/flow/executor.py)追踪槽位和步骤变化。
