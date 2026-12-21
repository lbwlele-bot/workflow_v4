# architecture-construction

这里保存架构手册和施工手册的版本化文档。

## 当前版本

- [v4/ARCHITECTURE.md](v4/ARCHITECTURE.md) 从 v3 工程基线说明主 Agent 与子 Agent 的分工、控板能力模型和交接边界。
- [v4/CONSTRUCTION.md](v4/CONSTRUCTION.md) 记录目录迁移及后续逐项固化控板方法的顺序。控板脚本随 [board-exec](../../.agents/skills/board-exec/SKILL.md) 维护。
- [workflow](../../.agents/skills/workflow/SKILL.md) 说明 case 中怎样发任务、写回执和续做。
- [benchmark](../../../support_level/benchmark/README.md) 是编译和板级评测入口。

## 历史版本

- [v3/ARCHITECTURE.md](v3/ARCHITECTURE.md) 和 [v3/CONSTRUCTION.md](v3/CONSTRUCTION.md)
  记录分布式 `RELATION.yaml` 关系层的设计和施工。
- `v2/ARCHITECTURE.md`
  v3 前的当前系统架构基线。
- `v2/CONSTRUCTION.md`
  v3 前的施工手册基线。
- `v2/previous/`
  更早的 v2 草稿快照，保留用于回看演进过程。
- `v1/`
  当前仓库没有可确认的完整 v1 文档快照，只保留说明。

## 版本使用原则

- 做当前系统维护，读 `v4/` 和相应 skill。
- 查关系索引的设计读 `v3/`，回看更早的系统演进读 `v2/` 和 `v2/previous/`。
- 不从旧版本文档里直接复制规则进当前系统；需要先按当前目录和真实 case 重新核对。
