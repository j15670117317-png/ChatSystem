# ChatSystem · 电商客服决策引擎

ChatSystem 是一个基于 FastAPI 的多轮客服后端。用户可以先用文字发起任务，再用订单或商品卡片补充信息。系统按用户保存对话和任务进度，下一轮从等待输入的步骤继续执行。

**技术栈**　Python 3.12+ · FastAPI · LangChain / ChatOpenAI · Jinja2 · YAML · SQLAlchemy AsyncIO · MySQL

[功能范围](#功能范围) · [决策流程](#决策流程) · [本地运行](#本地运行) · [接口验证](#接口验证) · [开发导航](#开发导航)

## 功能范围

| 场景 | 当前实现 | 外部依赖或限制 |
| --- | --- | --- |
| 订单状态、物流跟踪 | 收集订单号、调用业务接口、渲染回复 | 需要可用的电商 API |
| 商品问答 | 根据商品上下文获取资料，再生成回答 | [默认依赖装配](src/api/depends.py)只注册了商品知识提供器 |
| 订单卡片、商品卡片 | 记录当前关注对象，匹配等待中的槽位 | 接收结构化对象，未接入图片识别 |
| 退款申请、转人工 | 退款流程收集订单号和原因，两个流程均返回模板文案 | 尚未创建退款单或接入人工坐席 |
| 相似商品推荐 | YAML 已定义流程 | 推荐动作尚未注册 |

## 决策流程

以「帮我查一下物流」为例，第一轮需要识别用户想做什么，第二轮收到订单卡片时，只需判断这张卡片能否补上当前缺失的订单号。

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

### 文本消息如何变成业务动作

1. [规划器](src/plan/turn_planner.py)把流程目录、知识意图、任务状态、当前关注对象、历史消息和本轮文本填入 [Jinja2 提示词](src/prompts/jinja2/turn_plan.jinja2)。LangChain 通过 `JsonOutputParser` 解析模型输出，再构造 `TurnPlan`。
2. [校验器](src/plan/turn_plan_validator.py)要求任务、知识问答和闲聊中恰好有一个分支。任务分支可包含多条命令。启动流程时会检查流程名，恢复任务时会检查任务是否在暂停列表中。校验未通过时，[决策引擎](src/engine/dialogue_engine.py)转入澄清分支。
3. [任务处理器](src/task/handler.py)先执行命令，再由[流程执行器](src/task/flow/executor.py)按 [YAML](flow_config/user_flows.yml) 推进步骤。遇到缺失的必填信息时，执行器返回追问，保留当前步骤供下一轮继续。

### 两轮物流查询

| 时点 | 输入或事件 | 状态变化 |
| --- | --- | --- |
| 发起查询 | 用户发送「帮我查一下物流」 | 当计划启动 `logistics_tracking` 且没有订单号时，流程停在 `ask_order_number` |
| 选择订单 | 用户点击订单卡片 | 引擎记录 `focused_object`，检查当前收集步骤，直接生成 `set_slots` 命令，把卡片 ID 写入 `order_number` |
| 查询物流 | 执行 `action_lookup_logistics` | [物流动作](src/task/action/customer/logistics_tracking.py)把承运商、运单号和物流状态写入槽位，模板据此生成回复 |
| 流程结束 | 到达 `end` | 清空当前活动任务，将本轮消息追加到会话历史并保存 |

卡片走独立的对象分支，跳过文本规划。假如系统在等订单号，用户却选了商品卡片，引擎会记录这张卡片并追问意图，原订单号仍待补充。

### 任务切换与会话记忆

[DialogueState](src/domain/state.py) 将对话历史和任务进度分开保存。比如用户查物流时临时改问另一笔订单的状态，若规划器启动新流程，原物流任务会移入 `tasks.paused`，保留当时的步骤和槽位。

| [命令](src/plan/command.py) | 对任务状态的影响 |
| --- | --- |
| `start_flow` | 启动新流程，已有活动任务时先将其暂停 |
| `set_slots` | 将参数合并到当前任务的 `slots` |
| `resume_task` | 按任务 ID 恢复暂停任务，必要时暂停当前任务 |
| `cancel_task` | 按任务 ID 取消活动任务或暂停任务 |

[对话服务](src/service/dialogue_service.py)按 `sender_id` 读写状态。同一用户超过一小时未活动时，下一条消息会开启新的会话记录。创建会话的逻辑不会清空任务列表，因此会话超时和任务取消是两个独立事件。

## 本地运行

使用 Python 3.12+、uv 和 MySQL。首次运行先克隆仓库。已有本地副本时，在仓库根目录直接执行第三条命令。

```bash
git clone https://github.com/j15670117317-png/ChatSystem.git
cd ChatSystem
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

## 接口验证

[POST /api/chat](src/api/router.py) 接收 JSON。建议每次发送一种消息，字段定义见[请求与响应模型](src/api/schemas.py)。

| 字段 | 使用方式 |
| --- | --- |
| `sender_id` | 必填字符串。状态表主键最长 25 个字符，同一用户跨轮复用 |
| `text` | 文本消息。非空时优先进入文本分支 |
| `object` | 卡片消息。必填子字段为 `type` 和 `id`，可补充 `title` 与 `attributes` |
| `message_id` | 可选字符串，省略时服务生成 UUID |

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

响应包含 `sender_id`、`message_id` 和 `messages` 数组。一次请求可能返回多条消息，客户端应按顺序展示。

### 检查状态是否跨轮保存

可在两次请求后分别执行下面的只读查询。第一轮若已追问订单号，应看到 `logistics_tracking` 和 `ask_order_number`。第二轮完成物流查询并到达结束步骤后，活动任务字段应为空，会话历史仍保留。

```sql
SELECT sender_id,
       JSON_UNQUOTE(JSON_EXTRACT(state_json, '$.tasks.active.flow_id')) AS flow_id,
       JSON_UNQUOTE(JSON_EXTRACT(state_json, '$.tasks.active.step_id')) AS step_id,
       JSON_LENGTH(JSON_EXTRACT(state_json, '$.shared.sessions')) AS session_count
FROM dialogue_states
WHERE sender_id = 'demo-01';
```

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
