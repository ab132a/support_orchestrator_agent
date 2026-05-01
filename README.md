# Support Orchestrator Agent

一个更完整的“工单处理 / 客服研发协同 Agent”项目，采用多文件、多模块结构，适合作为简历项目、课程展示或二次开发基础。

## 项目亮点

- 多 Agent 协作：分类、实体提取、优先级判断、知识库匹配、路由、SLA、回复草拟
- 多模块后端结构：API、服务层、仓储层、模型层、种子数据、测试
- 可运行的工单流转：工单创建、状态更新、评论记录、重新 triage、统计面板
- 审计日志：保存每个 Agent 的输出，便于解释性展示
- 示例知识库和团队配置：开箱即用

## 目录结构

```text
support_orchestrator/
├── app/
│   ├── agents/          # 多 Agent 协同逻辑
│   ├── api/             # FastAPI 路由
│   ├── models/          # 数据模型 dataclass
│   ├── repositories/    # 数据访问层
│   ├── schemas/         # Pydantic 请求/响应模型
│   ├── services/        # 业务编排与服务层
│   ├── utils/           # 通用工具
│   ├── config.py
│   ├── database.py
│   └── main.py
├── scripts/             # 初始化和导入脚本
├── seed/                # 团队、知识库、样例工单
├── tests/               # 测试示例
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 核心功能

### 1. 工单 Intake
`POST /tickets`

输入客户标题、描述、渠道、环境等信息后，系统自动：

1. 判断工单类型
2. 提取订单号、错误码、URL、模块等实体
3. 评估优先级和情绪分值
4. 匹配知识库文章
5. 路由到合适团队
6. 计算 SLA 截止时间
7. 生成初步回复文案
8. 写入审计日志

### 2. 工单操作

- `GET /tickets` 查询工单
- `GET /tickets/{id}` 查询详情
- `POST /tickets/{id}/status` 更新状态
- `POST /tickets/{id}/comments` 添加评论
- `POST /tickets/{id}/rerun-triage` 重新执行 Agent 流程

### 3. 支撑接口

- `GET /teams`
- `GET /kb/articles`
- `GET /analytics/summary`
- `GET /health`

## 快速启动

### 方式一：本地运行

```bash
pip install -r requirements.txt
python -m scripts.seed_data
uvicorn app.main:app --reload
```

访问文档：

```text
http://127.0.0.1:8000/docs
```

### 方式二：加载样例工单

```bash
python -m scripts.load_sample_tickets
```

### 方式三：Docker

```bash
docker compose up --build
```

## 示例请求

```bash
curl -X POST 'http://127.0.0.1:8000/tickets' \
  -H 'Content-Type: application/json' \
  -d '{
    "title": "Production API returns 401 for webhook callbacks",
    "description": "All production webhook callbacks are failing with 401 after release. Impacting all tenants.",
    "customer_name": "Alice",
    "customer_email": "alice@example.com",
    "company": "Acme Corp",
    "channel": "slack",
    "environment": "production",
    "product_area": "webhooks"
  }'
```


## 可继续扩展的方向

- 接入真实 LLM（OpenAI / Azure OpenAI / 本地模型）替换规则 Agent
- 增加向量检索知识库
- 接入 Jira / 禅道 / 企业微信 / 邮件通知
- 增加前端管理台（React / Vue）
- 增加 RBAC 权限和多租户隔离
- 使用 Celery / RQ 做异步任务与消息队列
