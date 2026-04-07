# Project Alpha — 详细实现计划

本文档依据 [0001-spec.md](../w1/0001-spec.md)（Project Alpha Ticket 管理系统需求与设计）编制，用于指导从空仓库到可交付系统的分阶段实现。实现时应以规格文档为权威来源；若实现中发现与规格不一致之处，应先更新规格或在本计划中记录决策后再编码。

---

## 1. 目标与范围

### 1.1 目标

在本地开发环境中交付一套**单用户、无登录**的 Ticket 管理应用：PostgreSQL 持久化、FastAPI REST API、Vite + React + TypeScript 前端（Tailwind CSS、Shadcn UI），功能覆盖规格第 2 章所列 Ticket/标签/查询/列表行为，并满足第 4 章 API 约定与第 3 章数据模型。

### 1.2 范围边界（本迭代必须完成）

| 领域 | 必须交付 |
|------|----------|
| 数据 | `tickets`、`tags`、`ticket_tags` 表；`updated_at` 与 `completed_at` 触发器（或等价逻辑）；Alembic 迁移 |
| 后端 | `/api/v1` 下 Ticket、Tag 及 Ticket-Tag 关联端点；CORS；Pydantic 校验；分页与列表过滤/排序/搜索 |
| 前端 | 主布局（Header + 侧栏过滤 + 列表）；Ticket CRUD 与完成/取消完成；标签展示与添加/移除；标题搜索（防抖）；状态与标签过滤；删除二次确认；已完成样式区分 |
| 质量 | 后端 pytest 覆盖核心 API 与 CRUD；前端关键组件或流程测试（Vitest 或 E2E 任选其一作为最低线） |

### 1.3 延后或可选（规格中标注可选或附录「未来扩展」）

- 标签「全局删除未使用」「编辑标签名称/颜色」：按需实现，不阻塞 MVP。
- 多标签过滤的 **AND/OR 切换**：规格 2.3.1 提到两种逻辑；MVP 建议固定一种（见第 5.2 节）并在 UI 说明。
- 列表虚拟滚动、Redis 缓存、速率限制：非首版必须，可在性能阶段再加。
- 键盘快捷键（Ctrl+K、N、方向键等）：优先实现搜索聚焦与基础可访问性，其余可迭代。

---

## 2. 前置条件与环境

### 2.1 工具与版本

- Python 3.11+，包管理推荐 **uv**（与附录 A 一致）。
- Node.js 与 **yarn**（或 npm/pnpm，团队统一一种）。
- PostgreSQL 17+（本地），数据库名 `projectalpha`，用户/密码与规格 7.2.1 一致时可参考：`postgresql://postgres:postgres@localhost:5432/projectalpha`。

### 2.2 仓库结构建议

在单一仓库中分 `backend/` 与 `frontend/`（或规格 6.1 的 `backend/` + 根级前端目录），根目录提供简要 README：如何起 DB、迁移、起前后端。与规格 6.1 后端结构保持一致，前端单独初始化 Vite + React + TS。

### 2.3 实现前需统一的规格细节

以下点在编码前应定稿，避免返工：

1. **关联表外键类型**：规格 DDL 中 `tickets.id` 为 `BIGSERIAL`，`ticket_tags` 片段使用 `INTEGER`；迁移中应统一为 `BIGINT`，与主键一致。
2. **PostgreSQL 触发器语法**：规格中 `EXECUTE FUNCTION` 在部分版本写作 `EXECUTE PROCEDURE`；以实现时当前 Postgres 版本语法为准。
3. **标题搜索**：规格索引为 `to_tsvector('english', title)`，若标题主要为中文，后续可改为 `simple` 配置或 `ILIKE`；首版可按规格实现 `ILIKE` + 必要时 GIN，与「不区分大小写、模糊匹配」一致即可。
4. **`GET /tickets` 的 `total`**：规格示例用 `len(tickets)` 仅为示意；实现须用独立 `COUNT` 查询（相同过滤条件），避免分页后总数错误。
5. **`sort_by`**：需求 2.4.1 提到可按状态排序，API 查询参数列举为 `created_at` | `updated_at` | `title`；若产品需要按状态排序，应在 API 中增加 `status` 并在计划中验收。

---

## 3. 总体阶段划分

建议顺序：**数据库与迁移 → 后端核心 → 后端标签与关联 → 前端壳与 API 客户端 → 列表与过滤 → 表单与对话框 → 联调与打磨 → 测试与文档**。

```mermaid
flowchart LR
  A[DB 与 Alembic] --> B[FastAPI 模型与 CRUD]
  B --> C[REST 路由与校验]
  C --> D[前端项目与状态]
  D --> E[列表与筛选搜索]
  E --> F[创建编辑删除与标签]
  F --> G[联调 UX 与无障碍]
  G --> H[测试与交付]
```

---

## 4. 阶段一：数据库与 Alembic

### 4.1 任务清单

1. 初始化 `backend` 工程：`requirements.txt` / `pyproject.toml`（含 fastapi、uvicorn、sqlalchemy 2.x、pydantic 2.x、pydantic-settings、alembic、psycopg2-binary 或 asyncpg 按选型）。
2. 配置 `app/config.py`：`DATABASE_URL`、`API_V1_PREFIX`、`CORS` 相关项从环境变量读取；提供 `.env.example`。
3. 配置 `app/database.py`：`create_engine`、`SessionLocal`、`get_db` 依赖注入。
4. 用 Alembic 生成首版迁移：
   - 创建 `tickets`、`tags`、`ticket_tags`；
   - 索引：`status`、`created_at`、`tags.name`；标题检索按规格 GIN 或首版 `ILIKE` 策略二选一并写入迁移说明。
5. 在同一迁移或后续迁移中加入：
   - `update_tickets_updated_at` 触发器；
   - `set_completed_at` 触发器（完成时写入 `completed_at`，回退 pending 时置空）。
6. （可选）种子数据：附录 C 的示例 `INSERT`，仅开发环境执行，避免污染生产迁移逻辑。

### 4.2 验收标准

- `alembic upgrade head` 可在空库上成功执行。
- 手动插入 ticket 并更新 `title` 时 `updated_at` 变化；状态在 `completed`/`pending` 间切换时 `completed_at` 符合预期。

### 4.3 预估工作量

约 **0.5～1 天**（与规格 12.1 一致）。

---

## 5. 阶段二：后端 — 模型、Schema、CRUD

### 5.1 SQLAlchemy 模型

- `Ticket`：`status` 使用枚举或字符串 + 约束，与 `CHECK` 一致；`relationship` 与 `secondary=ticket_tags` 配置与规格 6.2.3 一致。
- `Tag`：`name` 唯一；`color` 非空。
- 关联表对象：若使用 `Table(...)`，列名与迁移一致。

### 5.2 Pydantic Schema

- `TicketCreate` / `TicketUpdate` / `TicketResponse` / `TicketListResponse`。
- `TagCreate` / `TagResponse` / `TagListResponse`；`TagResponse` 含 `ticket_count`（列表聚合时填充）。
- 创建 Ticket 时支持 `tag_ids`；`POST /tickets/{id}/tags` 支持 `tag_ids` 与 `tag_names`（不存在则创建标签并分配颜色，见 `color_generator`）。

### 5.3 CRUD 逻辑要点

| 功能 | 实现要点 |
|------|----------|
| 列表查询 | `status` 过滤；`search` 对 `title` `ILIKE`；`tag_ids` 多标签：**建议 MVP 为「ticket 须包含全部所选标签」**（AND）；若需 OR，增加查询参数 `tag_logic=and|or` 并补测试 |
| 排序 | `sort_by` + `order`，默认 `created_at` desc |
| 分页 | `limit`/`offset`；`total` 独立 count |
| 创建/更新 Ticket | 校验长度；更新不改动标签与状态（除非专用端点） |
| 完成/取消完成 | 更新 `status`；依赖触发器维护 `completed_at` |
| 标签 | 创建时自动生成颜色；`GET /tags` 带 `ticket_count` 子查询或聚合 |

### 5.4 验收标准

- 无路由情况下，通过 pytest + `TestClient` 或会话级 DB 可测通 CRUD 与过滤逻辑。

### 5.5 预估工作量

约 **1.5～2 天**。

---

## 6. 阶段三：后端 — REST 路由与横切能力

### 6.1 路由挂载

- `main.py`：`app` 实例、挂载 `APIRouter(prefix=settings.API_V1_PREFIX)`。
- Tickets：`GET ""`、`GET /{id}`、`POST ""`、`PUT /{id}`、`DELETE /{id}`、`PATCH .../complete`、`PATCH .../uncomplete`、`POST /{id}/tags`、`DELETE /{id}/tags/{tag_id}`。
- Tags：`GET ""`、`POST ""`。

### 6.2 错误与 HTTP 状态

- 资源不存在 → 404 + `detail`。
- 校验失败 → 422（FastAPI 默认）或 400，团队统一一种并在响应体中保持一致。
- 删除成功 → 204。

### 6.3 横切

- CORS：`allow_origins` 来自配置（开发 `http://localhost:5173`）。
- 可选：请求日志中间件（规格 6.4.2）。
- OpenAPI：确保各 `response_model` 正确，便于前端生成类型或对照。

### 6.4 验收标准

- Swagger UI 可完整试通所有端点；与规格第 4 章示例字段名一致。

### 6.5 预估工作量

约 **1 天**。

---

## 7. 阶段四：前端 — 工程搭建与数据层

### 7.1 脚手架

- Vite + React + TypeScript；配置路径别名；ESLint/Prettier 与规格附录 A 版本区间一致。
- 安装 Tailwind CSS 4、按 Shadcn 文档初始化组件（Button、Input、Dialog、AlertDialog、Card、Badge、Skeleton、Toast 等按需）。

### 7.2 API 与状态

- 封装 `fetch` 或 axios：`baseURL` 指向 `VITE_API_URL`（如 `http://localhost:8000/api/v1`）。
- 推荐 **TanStack Query** 做列表/详情的缓存与失效；全局筛选可用 **Zustand**（与规格 5.3.1 一致）或 URL query 同步，便于分享过滤状态。

### 7.3 类型定义

- TypeScript `Ticket`、`Tag` 与 API 响应对齐；枚举 `status`：`pending` | `completed`。

### 7.4 验收标准

- 能从浏览器控制台或简单页面调用 `GET /tickets`、`GET /tags` 并展示原始 JSON。

### 7.5 预估工作量

约 **0.5～1 天**。

---

## 8. 阶段五：前端 — 布局与列表

### 8.1 布局组件

- `Header`：Logo/标题、搜索框、`New Ticket` 按钮。
- `FilterSidebar`：状态单选（全部/待完成/已完成）；标签列表展示 `ticket_count`；清除过滤。
- 主区域：`TicketList` + `TicketCard`。

### 8.2 列表行为

- 请求参数与全局筛选、搜索词联动；加载中 Skeleton；空状态文案与插图占位。
- 已完成 Ticket：删除线或置灰等样式（规格 2.4.1）。
- 排序：若 API 支持，侧栏或下拉选择 `sort_by`/`order`。

### 8.3 SearchBar

- 输入防抖（约 300ms）；清除按钮；规格中的 Ctrl/Cmd+K 可作为增强。

### 8.4 验收标准

- 仅通过 UI 即可完成：按状态筛选、按标题搜索、列表反映后端数据。

### 8.5 预估工作量

约 **1.5～2 天**。

---

## 9. 阶段六：前端 — Ticket 与标签交互

### 9.1 TicketForm（创建/编辑）

- 标题、描述、标签选择；校验与后端一致。
- 创建：`POST /tickets`；编辑：`PUT /tickets/{id}`。

### 9.2 TagSelector / TagBadge

- 多选、可搜索；新标签名创建走 `POST /tags` 或 `POST /tickets/{id}/tags` 的 `tag_names`（与后端实现一致）。
- 展示移除：`DELETE /tickets/{id}/tags/{tag_id}`。

### 9.3 完成切换

- 调用 `PATCH .../complete` 与 `PATCH .../uncomplete`；乐观更新时注意失败回滚。

### 9.4 删除

- `ConfirmDialog`（AlertDialog）二次确认后 `DELETE`。

### 9.5 验收标准

- 全流程无需 Postman：创建带标签 Ticket → 编辑 → 切换完成 → 取消完成 → 删标签 → 删除 Ticket。

### 9.6 预估工作量

约 **2～2.5 天**。

---

## 10. 阶段七：联调、响应式与体验

### 10.1 联调

- 前后端统一错误提示（Toast）；网络错误与 404 区分展示。
- 标签过滤与搜索、分页组合场景逐项手测。

### 10.2 响应式（规格 5.4.1）

- `<768px`：侧栏改为抽屉或折叠；保证主要操作可达。

### 10.3 体验

- 列表项过渡动画（适度）；搜索高亮标题关键词（若实现成本低，可用字符串分割 + mark 样式）。

### 10.4 预估工作量

约 **1～1.5 天**。

---

## 11. 阶段八：测试与交付

### 11.1 后端（规格第 8 章）

- pytest：每个资源至少覆盖「成功路径 + 404 + 校验失败」；列表验证 `total`、过滤、分页。
- 可使用 `httpx.AsyncClient` 或 `TestClient`；数据库使用事务回滚或独立测试库。

### 11.2 前端

- Vitest + React Testing Library：TagBadge、FilterSidebar 状态、debounce 行为等。
- 或 Playwright 一条关键路径：登录无关下的创建→筛选→删除。

### 11.3 文档与运维

- `README`：环境变量、迁移、启动命令（规格 7.1）。
- OpenAPI 导出或内链 Swagger；可选「用户说明」短文档。

### 11.4 预估工作量

约 **1.5～2.5 天**。

---

## 12. 风险与缓解

| 风险 | 缓解 |
|------|------|
| 多标签过滤语义不清（AND/OR） | MVP 固定 AND，文档与 UI 写明；后续加参数 |
| 中英文搜索与 GIN 索引 | 首版 ILIKE；数据量大时再评估中文分词或 `simple` 配置 |
| 规格示例代码片段与 DDL 类型不一致 | 以迁移脚本为准；代码审查检查外键类型 |
| 前后端并行开发接口变更 | 先定 OpenAPI 与示例 JSON，再并行 |

---

## 13. 里程碑与进度表（建议）

| 里程碑 | 内容 | 目标完成（相对启动） |
|--------|------|------------------------|
| M1 | DB 迁移 + 触发器验证 | +2～3 天 |
| M2 | 后端 API 全绿 + pytest 核心通过 | +4～5 天 |
| M3 | 前端列表 + 筛选 + 搜索 | +6～7 天 |
| M4 | 表单 + 标签 + 完成/删除 | +8～9 天 |
| M5 | 联调 + 测试 + README | +10～13 天 |

与规格第 12 章「10～13 天」总工期对齐，可按人力并行压缩后端/前端重叠段。

---

## 14. 需求追溯简表（规格章节 → 实现位置）

| 规格章节 | 实现要点 |
|----------|----------|
| 2.1 | Ticket CRUD、完成/取消完成、删除确认 |
| 2.2 | 标签自动创建、去重、`POST/DELETE` 关联 |
| 2.3 | `GET /tickets` 查询参数；侧栏 + 搜索 |
| 2.4 | 列表字段、排序、样式 |
| 3 | Alembic + 触发器 |
| 4 | 路由与响应模型 |
| 5 | 组件拆分与 Zustand/Query |
| 6 | 后端目录与 CRUD |
| 7～8 | 部署说明与测试策略落地 |

---

## 15. 文档维护

- 本计划文件：**0002-implementation-plan.md**。
- 当 `0001-spec.md` 变更 API 或数据模型时，应同步更新本节追溯表与对应阶段任务。

---

**版本**: 1.0  
**依据文档**: `specs/w1/0001-spec.md` v1.0  
**状态**: 待实施
