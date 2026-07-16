# 旅游行程规划智能体

旅游行程规划智能体是一个面向个人出行规划的 Python 多 Agent 应用。用户只需要输入出发城市、出行日期、预算、人数、旅行风格和兴趣偏好，系统会自动生成一份结构化旅行方案，包括推荐目的地、交通估算、住宿建议、每日活动安排、预算明细和超预算调整建议。

这个项目的重点不是简单生成一段旅游文案，而是把一次旅行规划拆成多个职责清晰的智能体协作流程：先理解用户偏好，再选择目的地，然后并行规划交通、住宿和活动，最后用确定性的预算模块校验整体成本。如果方案超出预算，系统会进入预算调整循环，逐步压缩交通、住宿或活动成本，直到方案进入预算范围或达到调整上限。

项目适合作为 AI 应用原型、Agent 工作流学习项目、个人旅行助手雏形或后续接入真实票务/酒店/地点 API 的基础工程。

## 核心能力

- 根据用户预算、天数、人数、兴趣和旅行风格生成可执行行程。
- 使用多 Agent 拆分复杂规划任务，避免单个大 Prompt 难以维护。
- 支持真实 LLM 接入，也支持无 API Key 时使用本地规则兜底。
- 交通、住宿、活动并行规划，提升整体响应效率。
- 使用确定性预算计算，保证费用汇总和超预算判断可测试、可复现。
- 最多执行 3 轮预算降级调整，避免无限循环。
- 同时提供 Streamlit 可视化页面和 FastAPI 接口，方便演示和二次开发。

## 适用场景

- 个人旅行前快速生成初版行程。
- 演示多 Agent 工作流如何在真实业务中拆分职责。
- 作为 AI 产品 MVP 的后端和前端基础模板。
- 后续接入真实航班、火车、酒店、地图、天气、点评等 API。
- 用于学习 FastAPI、Streamlit、Pydantic 和 OpenAI-compatible LLM 接入方式。

## 工作流架构

```mermaid
flowchart TD
  U[用户输入] --> P[Preference Agent\n偏好标准化]
  P --> D[Destination Agent\n目的地推荐]
  D --> T[Transport Agent\n交通方案]
  D --> S[Stay Agent\n住宿建议]
  D --> A[Activity Agent\n每日活动]
  T --> B[Budget Agent\n预算校验]
  S --> B
  A --> B
  B -->|预算内| W[Itinerary Writer\n生成最终行程]
  B -->|超预算且未达上限| R[Adjustment Policy\n预算降级策略]
  R --> T
  R --> S
  R --> A
```

## Agent 职责

| Agent | 职责 | 输出 |
| --- | --- | --- |
| `PreferenceAgent` | 标准化用户输入，补齐默认兴趣和旅行节奏 | `Preferences` |
| `DestinationAgent` | 根据预算、天数、兴趣和季节选择目的地 | 主目的地与备选目的地 |
| `TransportAgent` | 生成往返交通估算方案 | 交通方式、路线、费用 |
| `StayAgent` | 按风格和预算规划住宿 | 住宿区域、类型、晚数、费用 |
| `ActivityAgent` | 生成每日早/中/晚活动安排 | `ActivityPlan` |
| `BudgetAgent` | 汇总费用并判断是否超预算 | 预算明细和调整建议 |
| `ItineraryWriter` | 汇总所有结果，生成面向用户的行程 Markdown | 最终行程文本 |

## 项目结构

```text
.
├── pyproject.toml
├── README.md
├── src/
│   └── travel_agent/
│       ├── agents/          # 各 Agent 的职责实现
│       ├── api/             # FastAPI 服务入口
│       ├── llm/             # LLM 客户端抽象
│       ├── models/          # Pydantic 数据模型
│       ├── tools/           # 本地规则与 Mock 数据
│       ├── ui/              # Streamlit 页面
│       └── workflow/        # 主编排器
└── tests/                   # 工作流测试
```

## 技术栈

- Python 3.10+
- FastAPI：提供 HTTP API。
- Streamlit：提供本地可视化交互页面。
- Pydantic：定义请求、状态和结果模型。
- httpx：调用 OpenAI-compatible LLM API。
- pytest：验证核心工作流。

## 安装

PowerShell：

```powershell
cd c:\Users\27295\travel-agent
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"
```

如果已经创建过虚拟环境，下次只需要：

```powershell
cd c:\Users\27295\travel-agent
.\.venv\Scripts\activate
```

## 配置 LLM

项目通过 `.env` 读取 LLM 配置。

复制环境变量示例：

```powershell
copy .env.example .env
```

`.env` 示例：

```env
LLM_BASE_URL=https://api.deepseek.com
LLM_API_KEY=your-api-key
LLM_MODEL=deepseek-v4-pro
LLM_TIMEOUT_SECONDS=45
MAX_BUDGET_ADJUSTMENT_ROUNDS=3
```

说明：

- `LLM_BASE_URL`：OpenAI-compatible API 地址。
- `LLM_API_KEY`：模型服务密钥。
- `LLM_MODEL`：模型名称。
- `MAX_BUDGET_ADJUSTMENT_ROUNDS`：超预算后的最大调整轮数。

如果不填写 `LLM_API_KEY`，系统会自动使用本地规则生成可演示结果。

## 启动 Streamlit 页面

推荐优先使用页面方式运行：

```powershell
streamlit run src/travel_agent/ui/streamlit_app.py
```

启动后访问：

```text
http://localhost:8501
```

页面支持填写：

- 出发城市
- 开始日期和结束日期
- 总预算
- 出行人数
- 旅行风格：`budget`、`comfort`、`luxury`
- 兴趣标签
- 特殊要求

生成结果会展示最终行程、预算概览、Agent 执行轨迹和预算调整轮次。

## 启动 API 服务

```powershell
uvicorn travel_agent.api.app:app --reload
```

健康检查：

```text
http://127.0.0.1:8000/api/health
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

规划接口：

```powershell
curl -X POST http://127.0.0.1:8000/api/plan `
  -H "Content-Type: application/json" `
  -d '{"departure_city":"上海","start_date":"2026-08-01","end_date":"2026-08-05","budget_cny":8000,"travelers":2,"style":"comfort","interests":["美食","历史"],"notes":"不要太赶"}'
```

## API 请求示例

`POST /api/plan` 请求体：

```json
{
  "departure_city": "上海",
  "start_date": "2026-08-01",
  "end_date": "2026-08-05",
  "budget_cny": 8000,
  "travelers": 2,
  "style": "comfort",
  "interests": ["美食", "历史", "自然风光"],
  "notes": "不要太赶，适合拍照"
}
```

核心响应字段：

```json
{
  "destination": {
    "city": "成都",
    "country": "中国"
  },
  "budget": {
    "total_cny": 6534,
    "budget_cny": 8000,
    "within_budget": true
  },
  "adjustment_rounds": 0,
  "llm_enabled": true,
  "summary_markdown": "# 成都 4 天游..."
}
```

## 测试

```powershell
pytest
```

当前测试覆盖：

- 正常预算下能够生成完整行程。
- 极低预算下会执行预算调整，并在达到上限后返回可解释结果。

## 关键设计取舍

- 工作流控制权集中在 `TravelPlanner`，Agent 不互相调用，减少隐式状态和链路回溯。
- `PlannerState` 是跨 Agent 传递的唯一状态容器，便于调试和测试。
- LLM 主要负责目的地推荐等开放式生成，预算计算保留在确定性 Python 代码中。
- API 与页面复用同一套 workflow，避免业务逻辑在前后端分叉。
- `LLMClient` 隔离模型供应商差异，后续可以替换为其他 OpenAI-compatible 模型。

## 后续扩展方向

- 接入真实航班、火车票、酒店和地点搜索 API。
- 增加天气、签证、安全提醒、亲子/老人友好度等约束。
- 引入用户历史偏好和收藏目的地，形成长期记忆。
- 增加导出 PDF、日历订阅和地图路线能力。
- 将当前固定工作流升级为更复杂的图式编排。