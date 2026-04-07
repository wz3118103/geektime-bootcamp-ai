# Project Alpha

基于规格 `specs/w1/0001-spec.md` 与实施计划 `specs/w1/0002-implementation-plan.md` 实现。

## 当前进度

- **阶段 1（本目录）**：`backend/` 内已完成数据库模型、Pydantic Schemas、Alembic 迁移（含 `updated_at` / `completed_at` 触发器）与最小 FastAPI 入口（`/health`）。
- **后续阶段**：REST API、前端等将在后续迭代中加入。

## 快速开始（后端）

见 [`backend/README.md`](backend/README.md)。

## 仓库路径说明

实施计划中的示例路径为 `w1/project-alpha`；本训练营代码放在 `week1/project-alpha`，内容对应同一套后端结构。
