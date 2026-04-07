# Project Alpha — Backend（阶段 1）

FastAPI 后端：PostgreSQL + SQLAlchemy + Alembic。阶段 1 包含数据模型、Pydantic Schemas、数据库迁移与触发器。

## 环境要求

- Python 3.11+
- PostgreSQL 12+（推荐 14+；触发器使用 `EXECUTE PROCEDURE`，与官方文档一致）

## 配置

```bash
cp .env.example .env
# 编辑 .env，设置 DATABASE_URL
```

默认连接示例：

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/projectalpha
```

请先创建数据库：

```sql
CREATE DATABASE projectalpha;
```

## 安装依赖

**推荐使用 uv**（与规格一致）：

```bash
cd backend
uv sync
```

**或使用 pip**：

```bash
pip install -r requirements.txt
```

若使用 `pip install -e .`，需本目录下已存在本 README（供 hatchling 读取）。

## 数据库迁移

在 `backend` 目录下执行：

```bash
alembic upgrade head
```

迁移链：`001_initial_schema`（表与索引）→ `002_add_triggers`（`updated_at` / `completed_at` 触发器）。

## 运行开发服务（健康检查）

```bash
uvicorn app.main:app --reload --port 8000
```

访问 `http://127.0.0.1:8000/health` 应返回 `{"status":"ok"}`。

## 目录说明

| 路径 | 说明 |
|------|------|
| `app/config.py` | `DATABASE_URL` 等配置 |
| `app/database.py` | Engine、Session、`Base` |
| `app/models/` | `Ticket`、`Tag`、`ticket_tags` |
| `app/schemas/` | Pydantic 请求/响应模型 |
| `app/main.py` | FastAPI 入口（阶段 1 仅 `/health`） |
| `alembic/versions/` | 迁移脚本 |

## PostgreSQL 版本说明

若使用 PostgreSQL 14+ 且创建触发器时报语法错误，可将迁移 `002_add_triggers.py` 中的 `EXECUTE PROCEDURE` 改为 `EXECUTE FUNCTION`（见当前 PostgreSQL 文档）。
