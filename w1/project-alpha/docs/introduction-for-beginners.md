# Project Alpha 入门全指南

面向刚接触 Web 全栈开发的读者：本文从**项目管理者与开发者**视角，按「整体 → 局部」「需求 → 设计 → 开发 → 部署 → 测试」的顺序介绍 [Project Alpha](../README.md)，并穿插前后端、打包、启动与相关语言的基础知识。详细安装步骤与 API 清单见文末「延伸阅读」中的专项文档。

---

## 1. 导读：本项目是做什么的？

**Project Alpha** 是一个轻量级的 **Ticket（待办/工单）管理工具**：

- 用 **标签（Tag）** 给事项分类（例如平台 `ios`、项目 `viking`、功能 `autocomplete`）。
- 支持 Ticket 的创建、编辑、删除、完成/取消完成，以及按标签筛选、按标题搜索等。
- **没有用户登录**：适合个人或小团队快速使用，开箱即用。

读完本文，你可以理解：浏览器里的页面如何与服务器、数据库协作；本仓库里前端、后端各自放什么；如何从源码安装、运行、构建，以及如何做基本测试。规格书里的功能细节可能与实现迭代不同步，**以代码与依赖版本为准**。

---

## 2. 仓库里两个路径： `w1` 与 `week1`

| 路径 | 说明 |
|------|------|
| [本仓库 `w1/project-alpha/`（当前目录的上一级）](../) | **完整项目**（前端 + 后端 + 文档 + 种子数据等）。根目录 [`Makefile`](../../../Makefile) 中 `PROJECT_DIR := w1/project-alpha`，`make w1-install` / `make w1-start` 等针对此目录。 |
| [`week1/project-alpha/`](../../../week1/project-alpha/) | 训练营中的 **阶段 1 后端骨架**示例，与 `w1` 同一套设计思路，但代码量更少；学习全栈请以 **`w1/project-alpha`** 为主。 |

下文若无特殊说明，均指 **`w1/project-alpha`**。

---

## 3. 整体架构（从浏览器到数据库）

典型访问路径如下：

1. 用户在 **浏览器** 中打开前端页面（开发时多为 `http://localhost:5173`）。
2. 前端（**React + Vite**）通过 **HTTP** 请求后端的 **REST API**，数据格式多为 **JSON**。
3. 后端（**FastAPI**）校验请求、执行业务逻辑，通过 **SQLAlchemy** 访问 **PostgreSQL**。
4. 数据库持久化 Ticket、标签及多对多关联；响应再经 JSON 返回前端展示。

```mermaid
flowchart LR
  subgraph client [Browser]
    UI[React_UI]
  end
  subgraph frontend [Frontend_DevServer]
    Vite[Vite]
  end
  subgraph backend [Backend]
    API[FastAPI]
    ORM[SQLAlchemy]
  end
  subgraph data [Data]
    PG[(PostgreSQL)]
  end
  UI -->|HTTP_JSON| API
  Vite -.->|serves| UI
  API --> ORM
  ORM --> PG
```

**几个名词**：

- **前端**：运行在用户浏览器里的界面与逻辑（本项目中由 Vite 在开发时提供打包与热更新）。
- **后端**：运行在服务器上的程序，对外提供 API，并连接数据库。
- **HTTP / REST**：浏览器用 URL + 方法（GET/POST/PATCH/DELETE 等）访问资源；**JSON** 是常用的数据交换格式。
- **CORS**：浏览器的一种安全策略；后端需允许前端来源（如 `http://localhost:5173`），否则浏览器会拦截跨域请求。配置见后端 `app/config.py` 中的 `ALLOWED_ORIGINS`。

**API 文档地址**（后端启动后）：

- Swagger UI：`http://localhost:8000/api/v1/docs`
- OpenAPI JSON：`http://localhost:8000/api/v1/openapi.json`

前缀来自配置项 `API_V1_PREFIX`（默认 `/api/v1`），与 [`backend/app/config.py`](../backend/app/config.py) 一致。

---

## 4. 需求与设计（从规格到代码）

正式的需求与设计说明见：

- [`specs/week1/0001-spec.md`](../../../specs/week1/0001-spec.md)
- 若团队使用另一份副本：[`specs/w1/0001-spec.md`](../../../specs/w1/0001-spec.md)

**用一句话概括功能**：管理 Ticket 与标签；支持列表筛选、搜索、排序、批量操作等（与 [`w1/project-alpha/README.md`](../README.md) 中的功能列表对齐）。实现时通常经历：写规格 → 设计数据模型与 API → 迁移数据库 → 写后端路由与 CRUD → 写前端页面与状态 → 测试与部署。

---

## 5. 前端：职责、目录与日常命令

### 5.1 前端在本项目里做什么？

- 渲染列表、表单、侧边栏等 **UI**。
- 响应用户操作（创建 Ticket、勾选标签、搜索等），调用 **HTTP 客户端**（如 Axios）访问后端 API。
- 在内存中维护 **状态**（例如当前筛选条件），必要时可做防抖、乐观更新等。

### 5.2 技术栈（与 `package.json` 一致）

| 技术 | 作用（小白版） |
|------|----------------|
| **TypeScript** | JavaScript 的超集，带**类型**，减少低级错误。 |
| **React** | 用**组件**拼装 UI；当前依赖为 React **19**（规格书若写 18，以仓库为准）。 |
| **Vite** | 开发时极快的本地服务器与热更新；**生产构建**产出静态文件。 |
| **Tailwind CSS** | 实用类名快速写样式；本仓库为 Tailwind **4**。 |
| **shadcn/ui**（基于 Radix） | 可复用的无障碍组件（按钮、对话框等）。 |
| **Zustand** | 轻量全局状态管理。 |
| **Axios** | 发起 HTTP 请求。 |
| **TanStack React Query** | 服务端状态缓存、请求去重与重试等（若页面中使用）。 |

### 5.3 推荐目录（[`frontend/src/`](../frontend/src/)）

| 路径 | 含义 |
|------|------|
| `components/` | 页面区块与 UI（如 `tickets/`、`tags/`、`layout/`） |
| `store/` | Zustand 等状态（如 `useTicketStore.ts`） |
| `lib/api.ts` | API 基础地址与请求封装 |
| `types/` | TypeScript 类型定义 |

### 5.4 常用脚本

在 `frontend` 目录下：

```bash
yarn install   # 安装依赖（首次或依赖变更后）
yarn dev       # 开发：通常 http://localhost:5173
yarn build     # 生产构建：TypeScript 检查 + Vite 打包，产出 dist/
yarn preview   # 本地预览构建结果（Makefile 的 w1-start 会用 preview 模式跑前端）
yarn lint      # ESLint 静态检查
```

**概念区分**：

- **`yarn dev`**：开发模式，改代码自动刷新，不强调最终包体积。
- **`yarn build` + `yarn preview`**：**打包**后的静态站点预览，更接近「部署到 Nginx/对象存储」后的行为。

---

## 6. 后端：职责、目录与日常命令

### 6.1 后端在本项目里做什么？

- 定义 **URL 路由**（如 `/api/v1/tickets`），处理查询参数与请求体。
- 用 **Pydantic** 做入参/出参校验与序列化。
- 用 **SQLAlchemy** 读写 **PostgreSQL**；复杂逻辑可放在 `crud/`。
- **Alembic** 管理数据库结构变更（迁移），保证多人/多环境结构一致。

### 6.2 技术栈（与 `pyproject.toml` 一致）

| 技术 | 作用（小白版） |
|------|----------------|
| **Python 3.11+** | 后端语言；类型标注可与编辑器、工具链配合。 |
| **FastAPI** | 现代异步 Web 框架，自动生成 OpenAPI 文档。 |
| **Pydantic v2** | 数据校验与设置（如环境变量 `DATABASE_URL`）。 |
| **SQLAlchemy 2.x** | ORM：用 Python 类映射表与关系。 |
| **Alembic** | 数据库迁移脚本版本化。 |
| **PostgreSQL** | 关系型数据库；本项目用其存储 Ticket、Tag 及关联表。 |
| **uvicorn** | ASGI 服务器，用于运行 FastAPI 应用。 |

### 6.3 推荐目录（[`backend/app/`](../backend/app/)）

| 路径 | 含义 |
|------|------|
| `main.py` | 创建 FastAPI 应用、挂载路由、CORS、中间件 |
| `api/` | 路由模块（如 `tickets.py`、`tags.py`） |
| `schemas/` | Pydantic 模型（请求/响应形状） |
| `models/` | SQLAlchemy 模型（表结构） |
| `crud/` | 数据库增删改查封装 |
| `alembic/` | 迁移脚本 |

### 6.4 常用命令（在 `backend` 目录）

```bash
uv sync                              # 用 uv 安装依赖（推荐）
cp .env.example .env                 # 配置 DATABASE_URL 等
uv run alembic upgrade head          # 应用迁移
uv run uvicorn app.main:app --reload --port 8000   # 开发启动
uv run pytest                        # 运行测试
```

入口模块为 `app.main:app`，与 README 一致。

---

## 7. 从零跑起来：推荐顺序

更细的命令与故障排查见 **[setup.md](./setup.md)**。精简流程：

1. 安装 **Python 3.11+**、**Node.js 18+**、**PostgreSQL 14+**，以及 **uv**、**yarn**。
2. 创建数据库（如 `projectalpha`），配置 `backend/.env` 中的 `DATABASE_URL`。
3. `cd backend && uv sync && uv run alembic upgrade head`（可选：`psql ... -f seed.sql`）。
4. `cd frontend && yarn install && yarn dev`。
5. 另开终端启动后端：`uv run uvicorn app.main:app --reload --port 8000`。

或从**仓库根目录**执行 `make w1-install`，再 `make w1-start`（同时起后端与前端 preview）。**Windows 用户注意**：根目录 `Makefile` 使用类 Unix 命令（如 `lsof`），在 **Git Bash** 或 **WSL** 下使用更顺畅；若在 **PowerShell** 中开发，可始终用手动两条命令分别启动前后端（见 [setup.md](./setup.md)）。

---

## 8. 打包、启动与部署（概念 + 本项目）

| 环节 | 含义 | 本项目中的做法 |
|------|------|----------------|
| **前端打包** | 把 TS/React 编译成浏览器可执行的 JS/CSS，并优化体积 | `yarn build` → 输出 `frontend/dist/` |
| **前端部署** | 将 `dist/` 放到静态文件服务器或 CDN | Nginx、S3 等（需配置 SPA 路由回退到 `index.html`） |
| **后端进程** | 长期运行 ASGI 应用 | 开发：`uvicorn`；生产：systemd、Docker、K8s 等 + 反向代理 |
| **环境变量** | 数据库 URL、CORS、运行环境等 | `backend/.env`；生产可单独维护 `.env.production` 等（见 [README](../README.md)） |

根目录 **`make w1-start`**：启动后端（8000）与前端 **`yarn preview`**（5173），适合快速联调已构建或预览场景；日常开发常改用 `yarn dev` 以获得更好热更新体验。

---

## 9. 测试

| 类型 | 说明 | 文档/位置 |
|------|------|-----------|
| 后端自动化测试 | `pytest`，覆盖 API 与数据层 | [TESTING.md](./TESTING.md)、`backend/tests/` |
| 手工 API 测试 | REST Client 等 | [test.rest](./test.rest) |
| 前端静态检查 | `yarn lint` | 在 `frontend` 目录执行 |

---

## 10. 前后端语言与语法入门（本项目够用版）

以下为「能读懂本仓库大部分代码」的最小集合，系统学习请配合官方文档。

### 10.1 TypeScript / JavaScript（前端）

- **变量**：`const`（不可重新赋值）、`let`（块级可变）；尽量用 `const`。
- **类型**：`interface` / `type` 描述对象形状；`: string`、`: number` 等标注变量与函数返回值。
- **函数**：箭头函数 `() => {}` 很常见；组件多为 `function TicketCard(props: Props) { ... }`。
- **异步**：`async/await` 与 `Promise`；API 调用多为异步。
- **模块**：`import X from '...'` / `export`，与 ES Module 一致。

**极简示例**（非本项目真实代码）：

```typescript
type Ticket = { id: string; title: string };

async function fetchTicket(id: string): Promise<Ticket> {
  const res = await fetch(`/api/v1/tickets/${id}`);
  return res.json() as Promise<Ticket>;
}
```

### 10.2 Python（后端）

- **缩进**表示代码块（无需大括号）。
- **类型标注**：`def add(a: int, b: int) -> int:`。
- **字典与列表**：`{"key": "value"}`、`[1, 2, 3]`。
- **虚拟环境与依赖**：本项目用 **uv** 管理；运行命令前多在项目目录下执行 `uv run ...`。

**极简示例**：

```python
def greet(name: str) -> str:
    return f"Hello, {name}"
```

### 10.3 SQL（了解即可）

关系型数据库用 **表** 存数据，用 **SQL** 查询。ORM（SQLAlchemy）会把 Python 操作转成 SQL。迁移文件（Alembic）本质是记录「表结构如何演变」，与手写 SQL 建表等价但可版本管理。

### 10.4 JSON 与 HTTP 方法（前后端都要懂一点）

- **JSON**：键值对文本格式，前后端交换数据常用。
- **GET**：查询；**POST**：常用来创建；**PATCH/PUT**：更新；**DELETE**：删除。具体以本仓库 API 实现为准，见 [api.md](./api.md)。

---

## 11. 延伸阅读

| 文档 | 内容 |
|------|------|
| [setup.md](./setup.md) | 安装与启动详解 |
| [api.md](./api.md) | API 说明 |
| [TESTING.md](./TESTING.md) | 测试说明 |
| [test.rest](./test.rest) | 可复制的 HTTP 请求样例 |
| [user-guide.md](./user-guide.md) | 使用侧功能说明 |
| [ci-cd-setup.md](./ci-cd-setup.md) | CI/CD |
| [pre-commit-setup.md](./pre-commit-setup.md) | 提交前检查 |
| [CHANGELOG.md](./CHANGELOG.md) | 变更记录 |

规格与实现计划：`specs/week1/` 或 `specs/w1/` 下的 `0001-spec.md`、`0002-implementation-plan.md`。

---

*文档版本与仓库代码同步维护；若你发现规格书与实现不一致，以依赖版本与源码为准。*
