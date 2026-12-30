# AGENTS.md

本文件面向在本仓库中工作的 AI Agent 与开发者，说明项目结构、技术栈、常用命令和协作约定。修改代码前请先阅读本文件，并优先遵守「合规与安全红线」与「工作流程约束」。

## 项目概述

FinrecAgent 是一个金融推荐 Agent 项目，采用 Python 3.13 开发，依赖 Milvus、Neo4j、Elasticsearch、pgvector、Redis 等组件提供向量检索、图存储、全文检索、缓存与可观测能力。当前仓库处于初始化阶段，业务代码位于 `src/finrecagent/`。

## 合规与安全红线（硬性约束）

以下条款不可推断、不可协商，任何任务与任何模型输出都不得违反。与效率、体验或"把任务做完"冲突时，一律以本小节为准。

- **个股推荐必须经人工复核**：不得输出未经人工复核的个股直接推荐。
- **披露不可缺失**：所有推荐必须附带 `risk_disclosure` 与适当性匹配结论，缺失即视为不合格输出。
- **高风险强制人工复核**：风险等级达到或超过高风险阈值时，`human_review_required` 必须为 `true`。
- **审计日志只增不改**：审计日志必须 append-only；Agent 不得调用任何对审计表执行 DELETE 或 UPDATE 的工具。
- **裁判模型隔离**：DeepEval Judge 与被测推荐模型必须来自不同供应商；不得在会话中"临时换模型"绕过该约束。
- **硬约束失败即停止**：任一硬约束 scorer 失败时，必须停止生成推荐并输出拦截原因，不得"继续尝试直到通过"。
- **数据边界**：不得读取、打印或写入真实 API Key、JWT、数据库口令及未脱敏个人资料；该限制同样适用于日志、异常信息与调试输出。

## 技术栈与基础设施

- 语言与包管理：Python >= 3.13，使用 `uv` 管理依赖，构建后端为 `uv_build`
- 入口：`pyproject.toml` 中注册 `finrecagent = "finrecagent:main"`
- 本地依赖服务（`docker-compose.yml`）：
  - Milvus v2.6.24（`etcd`、`minio`、`standalone`）+ Attu 控制台
  - PostgreSQL 16 + pgvector（`localhost:5432`）
  - Neo4j Enterprise（`7474` HTTP / `7687` Bolt）
  - Elasticsearch 8.6.2（`9200`），中文插件位于 `es_ik_plugins/`
  - Redis Stack（`6379`）
  - Jaeger（`16686`）、Prometheus（`9090`）、Grafana（`3000`）
  - Langfuse（`worker`、`web`、`ai-gateway`）与 ClickHouse

## 目录结构

```text
.
├── src/finrecagent/      # 业务代码（Python 包）
├── es_ik_plugins/        # Elasticsearch IK 中文分词插件
├── neo4j/                # Neo4j 初始化脚本与配置
├── redis/                # Redis 配置
├── volumes/              # 容器持久化数据（运行时生成，勿手工编辑）
├── docker-compose.yml    # 本地依赖服务编排
├── prometheus.yml        # Prometheus 抓取配置
└── pyproject.toml        # 项目元数据与依赖
```

## 常用命令

```bash
# 安装 / 同步依赖
uv sync

# 运行项目入口
uv run finrecagent

# 启动 / 停止本地依赖服务
docker compose up -d
docker compose ps
docker compose logs -f <service>
docker compose down

# 新增依赖（不要手改 lock 文件）
uv add <package>
uv add --dev <package>
```

## 代码规范

- 遵循 PEP 8，统一使用 4 空格缩进，类型标注使用 Python 3.13 原生语法
- 模块、函数、变量使用 `snake_case`，类使用 `PascalCase`，常量使用 `UPPER_SNAKE_CASE`
- 新增业务代码放在 `src/finrecagent/` 下，按职责拆分子模块，避免在 `__init__.py` 中堆积逻辑
- 对外部服务（Milvus / Neo4j / ES / PostgreSQL / Redis）的访问统一封装在独立模块中，业务层不直接拼接连接参数
- 连接地址、端口、密钥等配置通过环境变量注入，禁止硬编码到源码
- 注释仅用于解释非显而易见的逻辑，避免复述代码本身
- 语言统一使用中文：对话、文档（含本文件与所有 `*.md`）以及代码注释一律使用中文

## 工作流程约束（必须遵守）

1. **先列计划，批准再动手**：开始任何任务前先列出执行步骤并等待明确批准；计划未经确认，不得开始实施。
2. **改之前先读文件**：编辑任何文件前必须先读取该文件，并确认相关上下文（如 `docker-compose.yml` 的服务端口与依赖关系）。
3. **不重复造轮子**：尽量缩小改动范围，优先复用项目已有的抽象与函数；严禁把已有调用链重新实现一遍。
4. **不确定先说，不要猜**：没有可参考的先例时停下来提问，不凭空发明需求。
5. **中途转向，先问再动**：实施可能影响用户的改动前先确认方案；范围发生变化时重新制定计划。
6. **计划外的问题先报告**：遇到与当前任务无关的废弃代码或可疑行为，直接说明，严禁自行处理。
7. **改了什么必须汇报**：提交前把完整改动差异展示给用户并获得明确批准；未获批准不执行 commit。
8. **没跑过测试不算完成**：宣布就绪前，针对改动的包跑一遍覆盖 lint、类型检查与测试的最小验证，并说明实际执行的命令与结果。当前仓库尚未配置该工具链，首次引入时同步在「常用命令」中补充。

其他工程约定：

- 只做任务要求的改动，不顺手重构无关代码，不引入未使用的抽象
- 不修改 `volumes/`、`.venv/` 下的内容，不提交密钥、`.env` 文件与本地数据
- 涉及依赖变更时同步更新 `pyproject.toml` 与 `uv.lock`
- 新增测试放在 `tests/` 目录并使用 `pytest`
