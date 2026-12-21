# Compile 执行工作区

本目录供接收编译任务的 Terra High 使用。收到 `leger/` 内的任务单路径后，读取 [compile-execution](.agents/skills/compile-execution/SKILL.md)，按任务在对应 case 内准备、执行和验收构建。

共享资源从本仓库的 [support_level](../../support_level/README.md) 查找。以任务单和 case 文件为本轮状态依据。通过 [workflow](../.agents/skills/workflow/SKILL.md) 回传结果和证据。
