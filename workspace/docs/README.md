# workspace docs

这里放 `workspace/` 下的长期设计文档。

`workspace/` 根目录保存主 Agent 入口和本地 skill。控板方法脚本随 [board-exec](../.agents/skills/board-exec/SKILL.md) 放在 `scripts/`，评测从 [support_level/benchmark](../../support_level/benchmark/README.md) 进入。

架构、施工、历史版本和后续设计演进统一放在本目录，避免根目录同时出现
`ARCHITECTURE.md`、`CONSTRUCTION.md` 和版本文件造成混乱。

当前主要文档集：

- `architecture-construction/`
  架构手册与施工手册的版本化归档和当前版本。

推荐阅读：

1. [AGENTS.md](../AGENTS.md)
2. [v4 架构](architecture-construction/v4/ARCHITECTURE.md)
3. [v4 施工方案](architecture-construction/v4/CONSTRUCTION.md)
4. [workflow](../.agents/skills/workflow/SKILL.md)
5. [benchmark](../../support_level/benchmark/README.md)
