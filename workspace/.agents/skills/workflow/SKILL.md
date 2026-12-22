---
name: workflow
description: 帮助主 Agent 理解 NXP i.MX case 的整体流程，划分阶段、记录任务和回执，并根据结果切换下一步或续做。
---

# 工作步骤与交接

按 [AGENTS.md](../../../AGENTS.md) 确认整体工作顺序。主 Agent 用 `understanding` 理解问题，用 `support` 定位资源和证据，然后判断该进入 [compile](../compile/SKILL.md)、[board-exec](../board-exec/SKILL.md) 或其他阶段。具体工程判断和操作要求由对应 skill 提供给主 Agent。

实际 `compile` 和 `board-exec` 任务需要委派给子 Agent。主 Agent 明确目标、已确定的输入、允许范围和验收标准。子 Agent 使用专属执行工作区准备、执行并回传结果，主 Agent 根据回执和原始证据验收，再决定如何推进。

## 交接文件放在哪里

建立或复用 case 时，初始化 `support_level/work/<case>/leger/`。每次派发 `compile` 或 `board-exec` 步骤时，先创建 `<编号>-<步骤>-task.md`。该步完成或阻塞后，写同编号、同步骤的 `<编号>-<步骤>-result.md`。编号从 `01` 开始，按当前 case 的派发顺序递增。任务范围或判据需要改变时，保留本次结果，再派发新任务。

例如，第一次编译使用 `01-compile-task.md` 和 `01-compile-result.md`，随后上板使用 `02-board-exec-task.md` 和 `02-board-exec-result.md`。

[case 目录说明](../../../../support_level/work/README.md#交接记录怎么写)列出了任务和回执的命令。恢复旧 case 时，先用 `workflow.py status` 找未收回执的任务；没有未收回执的任务时，读最后一轮验收。把任务、清单、日志和工具状态交给执行方，核对原进程是否仍在跑，再决定是继续执行、补回执还是发下一单。README 只作导航，恢复可以直接从这些文件开始。

## 在 Codex 中派发并收回结果

1. 主 Agent 用 `workflow.py issue` 发布任务单。使用 [编译任务模板](../compile/assets/compile-task.md)或[板级任务模板](../board-exec/assets/board-exec-task.md)，给出已确定的输入、允许范围、验收和回传要求。通用做法由执行工作区的 skill 提供。
2. 为任务选择 [compile 执行入口](../../../compile/AGENTS.md) 或 [board-exec 执行入口](../../../board-exec/AGENTS.md)。复用对应工作区中空闲的 Terra High 实例时，只发本轮任务单绝对路径。新开实例时，调用 `spawn_agent` 显式传入 `model: "gpt-6.1-terra"`、`reasoning_effort: "high"`、`fork_turns: "none"`，消息给出执行入口和任务单的绝对路径。该配置启动失败时，按第 4 步记录阻塞。后续步骤依赖本轮结果时，先等本轮验收，再派发下一步。同一块板和对应串口同一时间只交给一个执行方。
3. 子 Agent 在任务规定的范围内执行，逐步保存使用的清单和原始输出，向主 Agent 回传结果、证据路径和实际停止点。编译子 Agent 自行核对 `prepare` 后执行 `run`，需要改变任务边界或补充关键输入时回交。主 Agent 按 agent ID 收取结果，再核对原始证据，用 `workflow.py record` 写同编号回执，记录验收结论和已明确的下一步，并用 `status` 核对配对。工具成功、阶段验收和运行态结论按各自证据记录。
4. 子 Agent 启动失败、退出后缺回执，或任务触发人工接手时，主 Agent 记录已取得的证据和阻塞点。续做先确认原执行已结束或接手边界已明确，再依据本地日志和现场状态决定补回执或重新派发。实板状态有变化或未核清时，后续动作按板级规则重新探测。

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
