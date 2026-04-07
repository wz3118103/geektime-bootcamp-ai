# Ticket 标签管理系统 - 需求与设计文档

## 1. 项目概述

### 1.1 项目背景
构建一个轻量级的 Ticket 管理工具，支持通过标签对 Ticket 进行分类和管理。系统采用前后端分离架构，无需用户认证系统，专注于核心的 Ticket 管理功能。

### 1.2 技术栈

| 层级 | 技术选型 |
|------|----------|
| 数据库 | PostgreSQL |
| 后端框架 | Python FastAPI |
| ORM | SQLAlchemy |
| 前端框架 | TypeScript + Vite |
| UI 框架 | Tailwind CSS + shadcn/ui |
| HTTP 客户端 | Axios / Fetch API |

### 1.3 项目目标
- 提供简洁直观的 Ticket 管理界面
- 支持灵活的标签分类系统
- 实现高效的搜索和筛选功能
- 保证系统稳定性和数据一致性

---

## 2. 功能需求

### 2.1 Ticket 管理

#### 2.1.1 创建 Ticket
- **功能描述**：用户可以创建新的 Ticket
- **输入字段**：
  - `title`（必填）：Ticket 标题，最大长度 200 字符
  - `description`（可选）：Ticket 详细描述，支持纯文本，最大长度 5000 字符
- **输出**：创建成功后返回完整的 Ticket 信息，包含唯一 ID 和创建时间
- **验证规则**：
  - 标题不能为空
  - 标题长度不超过 200 字符

#### 2.1.2 编辑 Ticket
- **功能描述**：用户可以修改已存在的 Ticket 信息
- **可编辑字段**：
  - `title`：Ticket 标题
  - `description`：Ticket 描述
- **输出**：更新后的完整 Ticket 信息
- **验证规则**：同创建 Ticket

#### 2.1.3 删除 Ticket
- **功能描述**：用户可以删除指定的 Ticket
- **行为**：删除 Ticket 时，同时删除该 Ticket 与标签的所有关联关系
- **输出**：删除成功确认

#### 2.1.4 完成 Ticket
- **功能描述**：用户可以将 Ticket 标记为已完成
- **行为**：
  - 将 `status` 字段设置为 `completed`
  - 记录 `completed_at` 时间戳
- **输出**：更新后的 Ticket 信息

#### 2.1.5 取消完成 Ticket
- **功能描述**：用户可以将已完成的 Ticket 恢复为未完成状态
- **行为**：
  - 将 `status` 字段设置为 `open`
  - 清空 `completed_at` 时间戳
- **输出**：更新后的 Ticket 信息

### 2.2 标签管理

#### 2.2.1 添加标签到 Ticket
- **功能描述**：为指定的 Ticket 添加一个或多个标签
- **输入**：标签名称列表
- **行为**：
  - 如果标签已存在，直接建立关联
  - 如果标签不存在，先创建标签再建立关联
  - 同一 Ticket 不能重复添加相同标签
- **输出**：更新后的 Ticket 信息（包含所有标签）

#### 2.2.2 从 Ticket 移除标签
- **功能描述**：从指定 Ticket 移除一个或多个标签
- **行为**：
  - 解除 Ticket 与标签的关联关系
  - 标签本身不会被删除（可能被其他 Ticket 使用）
- **输出**：更新后的 Ticket 信息

#### 2.2.3 标签自动补全
- **功能描述**：在添加标签时提供自动补全建议
- **行为**：根据已有标签列表，返回包含输入前缀的标签名称
- **输出**：匹配的标签名称列表

### 2.3 查询与筛选

#### 2.3.1 按标签筛选 Ticket
- **功能描述**：查看具有特定标签的 Ticket 列表
- **输入**：一个或多个标签名称
- **筛选逻辑**：
  - 单标签筛选：返回包含该标签的所有 Ticket
  - 多标签筛选：返回同时包含所有指定标签的 Ticket（AND 逻辑）
- **输出**：Ticket 列表，按创建时间倒序排列

#### 2.3.2 按 Title 搜索 Ticket
- **功能描述**：根据标题关键词搜索 Ticket
- **输入**：搜索关键词
- **搜索逻辑**：模糊匹配，不区分大小写
- **输出**：匹配的 Ticket 列表

#### 2.3.3 组合筛选
- **功能描述**：支持标签筛选与标题搜索的组合
- **行为**：返回同时满足标签条件和标题搜索条件的 Ticket

### 2.4 列表展示

#### 2.4.1 Ticket 列表
- **默认展示**：所有 Ticket，按创建时间倒序排列
- **展示信息**：
  - Ticket 标题
  - 状态（open/completed）
  - 关联标签
  - 创建时间
- **分页**：支持分页，每页默认 20 条记录

---

## 3. 数据模型设计

### 3.1 实体关系图

```
┌─────────────────┐       ┌─────────────────────┐       ┌─────────────────┐
│     tickets     │       │   ticket_tags       │       │      tags      │
├─────────────────┤       ├─────────────────────┤       ├─────────────────┤
│ id (PK)         │───┐   │ ticket_id (FK)      │   ┌───│ id (PK)         │
│ title           │   └───│ tag_id (FK)         │───┘   │ name (unique)   │
│ description     │       └─────────────────────┘       │ created_at      │
│ status          │                                     └─────────────────┘
│ created_at      │
│ updated_at      │
│ completed_at    │
└─────────────────┘
```

### 3.2 表结构详细设计

#### 3.2.1 tickets 表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| `id` | SERIAL | PRIMARY KEY | 主键，自增 |
| `title` | VARCHAR(200) | NOT NULL | Ticket 标题 |
| `description` | TEXT | NULLABLE | Ticket 详细描述 |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'open' | 状态：open/completed |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| `updated_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |
| `completed_at` | TIMESTAMP | NULLABLE | 完成时间 |

**索引**：
- `idx_tickets_status`：按状态查询
- `idx_tickets_created_at`：按创建时间排序
- `idx_tickets_title`：标题搜索（GIN 或 LIKE 前缀）

#### 3.2.2 tags 表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| `id` | SERIAL | PRIMARY KEY | 主键，自增 |
| `name` | VARCHAR(50) | NOT NULL, UNIQUE | 标签名称 |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**索引**：
- `idx_tags_name`：标签名称唯一索引

#### 3.2.3 ticket_tags 关联表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| `ticket_id` | INTEGER | NOT NULL, REFERENCES tickets(id) ON DELETE CASCADE | Ticket ID |
| `tag_id` | INTEGER | NOT NULL, REFERENCES tags(id) ON DELETE CASCADE | Tag ID |
| `created_at` | TIMESTAMP | NOT NULL, DEFAULT NOW() | 关联创建时间 |

**约束**：
- PRIMARY KEY (`ticket_id`, `tag_id`)：复合主键，防止重复关联

**索引**：
- `idx_ticket_tags_tag_id`：按标签查询 Ticket

---

## 4. API 接口设计

### 4.1 基础信息
- **Base URL**：`/api/v1`
- **数据格式**：JSON
- **字符编码**：UTF-8

### 4.2 Ticket API

#### 4.2.1 创建 Ticket
```
POST /api/v1/tickets

Request Body:
{
  "title": "string (required, max 200 chars)",
  "description": "string (optional, max 5000 chars)"
}

Response (201 Created):
{
  "id": 1,
  "title": "修复登录页面Bug",
  "description": "用户无法正常登录",
  "status": "open",
  "tags": [],
  "created_at": "2026-04-05T10:00:00Z",
  "updated_at": "2026-04-05T10:00:00Z",
  "completed_at": null
}

Error Response (400 Bad Request):
{
  "detail": "Title is required and cannot be empty"
}
```

#### 4.2.2 获取 Ticket 详情
```
GET /api/v1/tickets/{ticket_id}

Response (200 OK):
{
  "id": 1,
  "title": "修复登录页面Bug",
  "description": "用户无法正常登录",
  "status": "open",
  "tags": [
    {"id": 1, "name": "bug"},
    {"id": 2, "name": "high-priority"}
  ],
  "created_at": "2026-04-05T10:00:00Z",
  "updated_at": "2026-04-05T10:00:00Z",
  "completed_at": null
}

Error Response (404 Not Found):
{
  "detail": "Ticket not found"
}
```

#### 4.2.3 更新 Ticket
```
PATCH /api/v1/tickets/{ticket_id}

Request Body:
{
  "title": "string (optional)",
  "description": "string (optional)"
}

Response (200 OK):
{
  "id": 1,
  "title": "修复登录页面Bug - 已更新",
  "description": "更新后的描述",
  "status": "open",
  "tags": [...],
  "created_at": "2026-04-05T10:00:00Z",
  "updated_at": "2026-04-05T11:00:00Z",
  "completed_at": null
}
```

#### 4.2.4 删除 Ticket
```
DELETE /api/v1/tickets/{ticket_id}

Response (204 No Content)
```

#### 4.2.5 完成 Ticket
```
POST /api/v1/tickets/{ticket_id}/complete

Response (200 OK):
{
  "id": 1,
  "status": "completed",
  "completed_at": "2026-04-05T12:00:00Z",
  ...
}
```

#### 4.2.6 取消完成 Ticket
```
POST /api/v1/tickets/{ticket_id}/reopen

Response (200 OK):
{
  "id": 1,
  "status": "open",
  "completed_at": null,
  ...
}
```

#### 4.2.7 获取 Ticket 列表
```
GET /api/v1/tickets

Query Parameters:
- page: integer (default: 1)
- page_size: integer (default: 20, max: 100)
- status: string (optional, values: open, completed)
- tags: string (optional, comma-separated tag names)
- search: string (optional, title keyword search)

Response (200 OK):
{
  "items": [
    {
      "id": 1,
      "title": "修复登录页面Bug",
      "description": "...",
      "status": "open",
      "tags": [...],
      "created_at": "2026-04-05T10:00:00Z",
      "updated_at": "2026-04-05T10:00:00Z",
      "completed_at": null
    },
    ...
  ],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "total_pages": 5
}
```

### 4.3 Tag API

#### 4.3.1 为 Ticket 添加标签
```
POST /api/v1/tickets/{ticket_id}/tags

Request Body:
{
  "tags": ["bug", "high-priority"]
}

Response (200 OK):
{
  "id": 1,
  "tags": [
    {"id": 1, "name": "bug"},
    {"id": 2, "name": "high-priority"}
  ],
  ...
}
```

#### 4.3.2 从 Ticket 移除标签
```
DELETE /api/v1/tickets/{ticket_id}/tags

Request Body:
{
  "tags": ["bug"]
}

Response (200 OK):
{
  "id": 1,
  "tags": [
    {"id": 2, "name": "high-priority"}
  ],
  ...
}
```

#### 4.3.3 获取所有标签列表
```
GET /api/v1/tags

Query Parameters:
- search: string (optional, prefix search)

Response (200 OK):
{
  "items": [
    {"id": 1, "name": "bug", "ticket_count": 5},
    {"id": 2, "name": "feature", "ticket_count": 3},
    {"id": 3, "name": "high-priority", "ticket_count": 2}
  ]
}
```

---

## 5. 前端设计

### 5.1 页面结构

```
┌─────────────────────────────────────────────────────────────────┐
│                         Header                                  │
│  [Logo] Ticket Manager          [+ New Ticket]                  │
├─────────────────────────────────────────────────────────────────┤
│                        Filters Bar                              │
│  [Search Input]  [Status Filter]  [Tags Filter]                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │ Ticket Item                                             │   │
│   │ [○] Fix login page bug                  2026-04-05       │   │
│   │     [bug] [high-priority]                                 │   │
│   ├─────────────────────────────────────────────────────────┤   │
│   │ Ticket Item                                             │   │
│   │ [✓] Add user dashboard                  2026-04-04       │   │
│   │     [feature]                                             │   │
│   ├─────────────────────────────────────────────────────────┤   │
│   │ ...                                                      │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│                      [Pagination]                               │
└─────────────────────────────────────────────────────────────────┘
```

### 5.2 组件结构

```
src/
├── components/
│   ├── layout/
│   │   ├── Header.tsx           # 页面头部
│   │   └── Layout.tsx            # 页面布局容器
│   ├── ticket/
│   │   ├── TicketList.tsx       # Ticket 列表
│   │   ├── TicketItem.tsx       # 单个 Ticket 卡片
│   │   ├── TicketForm.tsx       # 创建/编辑表单
│   │   └── TicketDetail.tsx     # Ticket 详情弹窗
│   ├── tag/
│   │   ├── TagBadge.tsx        # 标签徽章
│   │   ├── TagFilter.tsx       # 标签筛选器
│   │   └── TagInput.tsx        # 标签输入（带自动补全）
│   └── common/
│       ├── SearchInput.tsx     # 搜索输入框
│       ├── Pagination.tsx       # 分页组件
│       └── StatusBadge.tsx      # 状态徽章
├── hooks/
│   ├── useTickets.ts           # Ticket 数据管理
│   └── useTags.ts              # Tag 数据管理
├── services/
│   └── api.ts                  # API 请求封装
├── types/
│   └── index.ts                # TypeScript 类型定义
└── lib/
    └── utils.ts                # 工具函数
```

### 5.3 交互设计

#### 5.3.1 创建 Ticket
1. 点击「+ New Ticket」按钮
2. 弹出创建表单 Dialog
3. 输入标题（必填）和描述（可选）
4. 可选择添加标签（支持自动补全）
5. 点击「Create」提交
6. 成功后关闭弹窗，刷新列表

#### 5.3.2 编辑 Ticket
1. 点击 Ticket 卡片的编辑按钮
2. 弹出编辑表单 Dialog（预填当前数据）
3. 修改字段后点击「Save」
4. 成功后关闭弹窗，更新列表项

#### 5.3.3 完成/取消完成 Ticket
1. 点击 Ticket 左侧的复选框
2. 状态切换，UI 即时更新
3. 显示 Toast 提示操作成功

#### 5.3.4 删除 Ticket
1. 点击 Ticket 卡片的删除按钮
2. 弹出确认对话框
3. 确认后删除，从列表移除

#### 5.3.5 标签筛选
1. 在筛选栏点击标签选择器
2. 下拉显示所有可用标签
3. 选择一个或多个标签
4. 列表即时更新为包含所选标签的 Ticket

#### 5.3.6 标题搜索
1. 在搜索框输入关键词
2. 防抖 300ms 后触发搜索
3. 列表更新为匹配结果

### 5.4 状态管理
使用 React Query (TanStack Query) 进行服务端状态管理：
- 自动缓存 API 响应
- 后台自动重新验证
- 乐观更新（完成/取消完成操作）

---

## 6. 后端架构设计

### 6.1 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库连接
│   ├── models/
│   │   ├── __init__.py
│   │   ├── ticket.py           # Ticket 模型
│   │   └── tag.py              # Tag 模型
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── ticket.py           # Ticket Pydantic 模型
│   │   └── tag.py              # Tag Pydantic 模型
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── tickets.py          # Ticket 路由
│   │   └── tags.py              # Tag 路由
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ticket_service.py   # Ticket 业务逻辑
│   │   └── tag_service.py      # Tag 业务逻辑
│   └── utils/
│       └── __init__.py
├── alembic/                    # 数据库迁移
│   ├── versions/
│   └── env.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_tickets.py
│   └── test_tags.py
├── requirements.txt
└── alembic.ini
```

### 6.2 依赖项

```
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
alembic>=1.12.0
pydantic>=2.0.0
python-dotenv>=1.0.0
httpx>=0.24.0  # 测试用
pytest>=7.4.0
```

### 6.3 配置管理

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Ticket Manager"
    database_url: str
    cors_origins: list[str] = ["http://localhost:5173"]

    class Config:
        env_file = ".env"
```

### 6.4 错误处理

统一错误响应格式：
```json
{
  "detail": "Error message here",
  "code": "TICKET_NOT_FOUND"
}
```

自定义异常：
- `TicketNotFoundException`：Ticket 不存在
- `ValidationException`：数据验证失败
- `DatabaseException`：数据库操作失败

---

## 7. 数据库初始化

### 7.1 初始化脚本

```sql
-- 创建数据库
CREATE DATABASE ticket_manager;

-- 连接数据库后执行
\c ticket_manager;

-- 创建表结构见 3.2 节
```

### 7.2 示例数据

```sql
-- 插入示例标签
INSERT INTO tags (name) VALUES
  ('bug'),
  ('feature'),
  ('enhancement'),
  ('high-priority'),
  ('low-priority'),
  ('documentation');

-- 插入示例 Ticket
INSERT INTO tickets (title, description, status) VALUES
  ('修复登录页面验证错误', '用户反馈登录时偶发验证失败', 'open'),
  ('添加用户仪表盘功能', '实现用户数据可视化展示', 'open'),
  ('优化数据库查询性能', '当前首页加载较慢，需要优化', 'completed');

-- 关联标签
INSERT INTO ticket_tags (ticket_id, tag_id)
SELECT 1, id FROM tags WHERE name = 'bug'
UNION ALL
SELECT 1, id FROM tags WHERE name = 'high-priority'
UNION ALL
SELECT 2, id FROM tags WHERE name = 'feature'
UNION ALL
SELECT 3, id FROM tags WHERE name = 'enhancement';
```

---

## 8. 非功能性需求

### 8.1 性能要求
- API 响应时间 < 200ms（P95）
- 前端首屏加载时间 < 3s
- 支持 100+ 并发用户

### 8.2 安全性
- 输入验证：所有用户输入必须验证和清理
- SQL 注入防护：使用 ORM 参数化查询
- XSS 防护：前端输出转义
- CORS 配置：限制允许的源

### 8.3 可维护性
- 代码注释覆盖关键业务逻辑
- API 文档自动生成（Swagger/OpenAPI）
- 统一的代码风格（Ruff/Black for Python, ESLint/Prettier for TypeScript）

### 8.4 可扩展性
- 预留用户系统扩展接口
- 数据库设计支持未来添加更多字段
- API 版本化设计

---

## 9. 测试策略

### 9.1 后端测试
- **单元测试**：Services 层业务逻辑测试
- **集成测试**：API 端点测试，使用测试数据库
- **测试覆盖率**：目标 > 80%

### 9.2 前端测试
- **组件测试**：使用 Vitest + React Testing Library
- **E2E 测试**：使用 Playwright（可选）

---

## 10. 部署说明

### 10.1 开发环境
```bash
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev
```

### 10.2 生产环境
- 后端：使用 Gunicorn + Uvicorn
- 前端：静态文件托管（Nginx/CDN）
- 数据库：PostgreSQL 主从配置
- 容器化：Docker + Docker Compose

---

## 11. 后续迭代规划

### Phase 2（未来功能）
- [ ] 用户认证与授权系统
- [ ] Ticket 评论功能
- [ ] Ticket 优先级字段
- [ ] 截止日期提醒
- [ ] 数据导出功能
- [ ] 活动日志审计

### Phase 3（高级功能）
- [ ] 团队协作功能
- [ ] 看板视图
- [ ] 自定义字段
- [ ] Webhook 集成
- [ ] API 限流

---

## 附录：技术决策记录

### ADR-001: 选择 FastAPI 作为后端框架
**背景**：需要高性能、易维护的后端框架
**决策**：选择 FastAPI
**理由**：
- 原生支持异步
- 自动生成 OpenAPI 文档
- 类型提示支持好
- 性能优异

### ADR-002: 选择 React Query 进行状态管理
**背景**：需要管理服务端状态
**决策**：使用 TanStack Query
**理由**：
- 自动缓存和重新验证
- 乐观更新支持
- 简化异步状态管理
- 避免手动管理 loading/error 状态