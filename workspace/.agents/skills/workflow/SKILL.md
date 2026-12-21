---
name: workflow
description: 帮助主 Agent 理解 NXP i.MX case 的整体流程，划分阶段、记录任务和回执，并根据结果切换下一步或续做。
---

# 工作步骤与交接

按 [AGENTS.md](../../../AGENTS.md) 确认整体工作顺序。主 Agent 用 `understanding` 理解问题，用 `support` 定位资源和证据，然后判断该进入 [compile](../compile/SKILL.md)、[board-exec](../board-exec/SKILL.md) 或其他阶段。具体工程判断和操作要求由对应 skill 提供给主 Agent。

实际 `compile` 和 `board-exec` 任务需要委派给子 Agent。主 Agent 准备任务并明示可用的输入、工具和材料；子 Agent 根据交付内容执行并回传；主 Agent 根据回执和原始证据验收，再决定如何推进。

## 交接文件放在哪里

建立或复用 case 时，初始化 `support_level/work/<case>/leger/`。每次派发 `compile` 或 `board-exec` 步骤时，先创建 `<编号>-<步骤>-task.md`。该步完成或阻塞后，写同编号、同步骤的 `<编号>-<步骤>-result.md`。编号从 `01` 开始，按当前 case 的派发顺序递增。任务范围或判据需要改变时，保留本次结果，再派发新任务。

例如，第一次编译使用 `01-compile-task.md` 和 `01-compile-result.md`，随后上板使用 `02-board-exec-task.md` 和 `02-board-exec-result.md`。

[case 目录说明](../../../../support_level/work/README.md#交接记录怎么写)列出了任务和回执的命令。恢复旧 case 时，先找到未收回执的任务，对照已有证据判断是继续原任务、补写结果还是发布新任务。

## 进入下一步前

任务文件写清目标、输入、允许的动作、执行前提、停止条件和回传要求。回执按对应阶段的 skill 写实际结果及必要的文件路径。主 Agent 根据回执、现有状态和原始日志完成验收与排查。

后续步骤可能更新 `state/`。回看本次执行时，以这份回执和它引用的本次原始证据为依据。

## 根据结果继续

每个阶段结束后，把结果和 case 目标对照，判断继续当前任务、回到问题分析、进入下一阶段或结束 case。例如，编译完后按验证目标决定是否增加板级步骤，已有适用产物时也可以直接进入板级阶段。遇到阻塞时保留现场证据，再回到负责该问题的阶段处理。

形成一种可复用控板方法时，按 [board-exec](../board-exec/SKILL.md) 完成实测和固化，并在 [板级 benchmark](../../../../support_level/benchmark/board-exec/README.md) 记录相应评测。

## 使用 case 里已有的状态文件

| 文件 | 维护方 | 用途 |
| --- | --- | --- |
| `state/software-state.yaml` | `compile-tool` | 保存工具确认的构建状态和产物信息。 |
| `state/handoff.yaml` | `compile` | 记录供板级步骤使用的部署组合。 |
| `state/ledger.yaml` | `board-exec` | 保存继续推进需要的板级事实、证据和下一步，原始输出留在 `logs/`。 |

字段和生成时机沿用 `compile` 与 `board-exec` 中的说明。进入下一步时，用 case 中的交接和实际证据恢复上下文。
