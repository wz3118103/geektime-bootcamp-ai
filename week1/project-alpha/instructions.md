# Instructions
## project alpha 需求和设计文档

构建一个简单的，使用标签分类和管理 ticket 的工具。基于postgres数据库，后端使用python fast API，前端使用typescript/vite/tailwind/shadcn。无需用户系统，当前用户可以：

- 创建/编辑/删除/完成/取消完成 ticket
- 添加/删除 ticket 的标签
- 按照不同的标签查看ticket列表
- 按title搜搜ticket

按照这个想法，帮我生成详细的需求和设计文档，放在仓库根目录 `specs/week1/0001-spec.md`，输出为中文。

## implementation plan

按照 ./specs/w1/0001-spec.md中的需求和设计文档，生成一个详细的实现计划，放在 ./specs/week1/0002-implementation-plan.md文件中，输出为中文。

## phased implementation

按照 ./specs/w1/0002-implementation-plan.md文件完整实现这个项目的phase 1代码，代码放到week1/project-alpha下面。

开发phase 2全部功能。

根据rest client撰写test.rest文件，里面包含对所有支持的API的测试。

添加一个seed.sql里面放50个meaningful的ticket和几十个tags（包含platform tag, 如ios, project tag如viking，功能性tag如autocomplete，等等）。要求seed.sql正确，能够通过psql执行。

构建phase 4的所有任务。

目前貌似CSS有问题，请修复。

完成phase 5 & 6.

在根目录下的Makefile添加启动app的方法，不用使用start.sh。

为这些makefile target添加prefix "w1-"，并减少合并target，比如make w1-install。未来还有更多的项目要添加进来。

## precommit & github action

use pre-commit to init the config and setup precommit for python and typescript for this project, also setup github action properly.

precommit config should be under root directory of git repo.

## 优化UI

按照apple website的设计风格，think ultra hard，优化UI和UX。