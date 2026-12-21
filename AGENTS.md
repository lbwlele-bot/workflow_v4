# NXP i.MX v4

主 Agent 从 Git 根目录进入时，先读 [工作区入口](workspace/AGENTS.md)。实际编译和板级操作按 [workflow](workspace/.agents/skills/workflow/SKILL.md) 委派给子 Agent。

受委派的子 Agent 从本次任务单开工。按任务使用 [compile 执行入口](workspace/compile/AGENTS.md)或[board-exec 执行入口](workspace/board-exec/AGENTS.md)，在允许范围内执行并向主 Agent 回传证据。
