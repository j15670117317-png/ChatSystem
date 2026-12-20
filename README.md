# ChatSystem · 电商客服决策引擎

用户先问「我的快递到哪了？」，再点选一张订单卡片。系统记住当前任务正在等待订单号，从卡片中提取 ID，继续查询物流。对话历史和任务进度按 `sender_id` 保存在 MySQL 中。

## 决策流程

```mermaid
flowchart TD
    A["加载用户状态"] --> B{"消息类型"}
    B -->|文本| C["生成并校验 TurnPlan"]
    B -->|卡片| D{"匹配当前待填槽位？"}
    C -->|任务| E["执行 YAML 流程"]
    C -->|知识或闲聊| F["商品问答或闲聊回复"]
    C -->|校验失败| G["追问澄清"]
    D -->|是| E
    D -->|否| G
    E --> H["保存状态并返回消息"]
    F --> H
    G --> H
```

- **文本规划**　[规划器](src/plan/turn_planner.py)结合历史消息、任务状态和流程目录生成计划。[校验器](src/plan/turn_plan_validator.py)检查分支是否唯一、流程名是否存在、待恢复任务是否已暂停。
- **卡片补参**　[对话引擎](src/engine/dialogue_engine.py)直接匹配订单或商品卡片和当前槽位。匹配成功后执行 `set_slots`，无需再次调用文本规划器。
- **任务切换**　[任务状态](src/domain/state.py)记录当前流程、步骤和槽位。启动新任务时可暂停原任务，之后按任务 ID 恢复。
- **业务执行**　[流程执行器](src/task/flow/executor.py)按 [YAML 配置](flow_config/user_flows.yml)收集参数、调用动作并渲染回复。

订单状态和物流查询已有[业务动作](src/task/action/register.py)，商品问答从外部 API 获取资料。卡片只支持结构化数据。退款和转人工目前返回模板文案，尚未对接退款系统或坐席。相似商品推荐仅配置了流程。

## 本地运行

在仓库根目录使用 Python 3.12+ 和 uv 执行 `uv sync --frozen`。按[配置定义](src/config/config.py)创建本地 `.env`，替换以下示例值。

```dotenv
API_KEY=replace_me
BASE_URL=https://model.example.com/v1
CHAT_MODEL=your_chat_model
EMBEDDING_MODEL=your_embedding_model
DATABASE_URL=mysql+aiomysql://app:replace_me@127.0.0.1:3306/chat_system
COMMERCE_API_BASE_URL=https://commerce.example.com
```

在连接串指定的 MySQL 数据库中创建[状态表](src/repository/orm/dialogue_state.py)。

```sql
CREATE TABLE IF NOT EXISTS dialogue_states (
    sender_id VARCHAR(25) PRIMARY KEY,
    state_json TEXT NOT NULL
) CHARACTER SET utf8mb4;
```

启动 [FastAPI 服务](src/api/router.py)。

```bash
uv run --frozen uvicorn api.app:app --app-dir src --host 127.0.0.1 --port 18082
```

## 验证两轮物流查询

另开终端，先发送第一条请求。收到订单号追问后，沿用同一个 `sender_id` 发送订单卡片，将 `DEMO-1001` 换成测试订单号。

```bash
curl -sS http://127.0.0.1:18082/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"sender_id":"demo-01","text":"帮我查一下物流"}'

curl -sS http://127.0.0.1:18082/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"sender_id":"demo-01","object":{"type":"order","id":"DEMO-1001"}}'
```

[物流动作](src/task/action/customer/logistics_tracking.py)向 `COMMERCE_API_BASE_URL` 下的 `/orders/{order_number}/logistics` 发起 GET 请求，读取 `data.logistics_company`、`data.tracking_number` 和 `data.status`。客户端按顺序展示响应中的 `messages` 列表。

如果第二轮仍在追问，先检查两次请求的 `sender_id` 是否一致，以及卡片请求是否同时带有非空 `text`。有文本时接口优先走文本分支。
