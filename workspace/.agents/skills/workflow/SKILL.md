---
name: workflow
description: 处理 NXP i.MX case 中的步骤拆分、阶段交接和断点续做。用于从一个工作步骤进入另一个步骤，例如从编译产物进入板级执行，或根据板级结果返回问题分析和编译。当前由同一个 Agent 依次推进并记录交接。
---

# 工作步骤与交接

按 [AGENTS.md](../../../AGENTS.md) 确认整体工作顺序。用 `understanding` 理解当前问题，用 `support` 定位资源和已有证据。由同一个 Agent 在执行 `compile` 或 `board-exec` 的实际 case 里发任务、执行、写回执，再根据结果决定下一步。

## 交接文件放在哪里

建立或复用 case 时，初始化 `support_level/work/<case>/leger/`。每次派发 `compile` 或 `board-exec` 步骤时，先创建 `<编号>-<步骤>-task.md`。该步完成或阻塞后，写同编号、同步骤的 `<编号>-<步骤>-result.md`。编号从 `01` 开始，按当前 case 的派发顺序递增。任务范围或判据需要改变时，保留本次结果，再派发新任务。

例如，第一次编译使用 `01-compile-task.md` 和 `01-compile-result.md`，随后上板使用 `02-board-exec-task.md` 和 `02-board-exec-result.md`。

从项目根目录运行 [workflow.py](scripts/workflow.py)。下面用 `CASE` 表示已建立的 case 目录，`TASK_BODY.md` 和 `RESULT_BODY.md` 表示准备好的 Markdown 正文文件。正文也可以通过标准输入传入，参数写 `-`。

```sh
python3 workspace/.agents/skills/workflow/scripts/workflow.py init CASE
python3 workspace/.agents/skills/workflow/scripts/workflow.py status CASE
python3 workspace/.agents/skills/workflow/scripts/workflow.py issue CASE compile TASK_BODY.md
python3 workspace/.agents/skills/workflow/scripts/workflow.py record CASE 01-compile-task.md RESULT_BODY.md
```

`issue` 返回实际生成的任务文件名。写回执时用该文件名；派发板级步骤时把 `compile` 换成 `board-exec`。恢复旧 case 时，用 `status` 找到没有回执的步骤，读原任务和已有执行证据，然后继续原任务或补写有证据的结果。重发之前先弄清旧任务停在哪里，板级动作仍按 `board-exec` 的现场探测规则确认。

## 进入下一步前

在任务文件中写清当前要解决的问题、输入及其位置、允许的动作、执行前提、完成判据和要返回的证据。在回执中记录实际结果、证据或产物路径以及未解决项。现有状态和原始日志使用 case 内的路径引用。

把本次实际使用的版本或产物身份、实际观察和判据结果写进回执。后续步骤可能更新 `state/`，回看本次执行时以这份回执和它引用的本次原始日志为依据。

| 步骤 | 进入时核对 | 结束时留下 |
| --- | --- | --- |
| [编译](../compile/SKILL.md) | 构建对象、版本、输入及预期产物。把这些要求落实到 `compile-tool` 现有清单或请求中。 | 实际使用的清单或请求、构建结果、产物和日志。真实编译按 `compile` 的规则走 `compile-tool`。 |
| [板级执行](../board-exec/SKILL.md) | 验证目标、选定产物、目标板、允许动作和要观察的现象。用 `handoff.yaml` 核对部署组合（适用时），用 fresh probe 确认现场条件。 | 验证判据是否达到、实际观察、`ledger.yaml` 和原始日志。现场探测和动作前后核验按 `board-exec` 执行。 |

## 根据结果继续

编译结束后，先根据 case 目标判断是否需要上板。需要时，明确板级验证目标，选定要消费的产物，再进入 `board-exec`。已有合适产物的 case 可以直接准备板级步骤。

步骤未完成时，记录卡在哪一步、观察到了什么、有哪些证据。涉及现场条件时，和工程师核实并一起复测。超出当前任务的构建范围、部署组合或板级动作时，回到这一步的任务和回执重新定范围。根据结果决定继续当前任务、回到问题分析、发布下一任务或结束 case。

## 使用 case 里已有的状态文件

| 文件 | 维护方 | 用途 |
| --- | --- | --- |
| `state/software-state.yaml` | `compile-tool` | 保存工具确认的构建状态和产物信息。 |
| `state/handoff.yaml` | `compile` | 编译产物要上板时，给出成套产物、部署方式、执行前提和验证重点，由 `board-exec` 核对和消费。 |
| `state/ledger.yaml` | `board-exec` | 保存继续推进需要的板级事实、证据和下一步，原始输出留在 `logs/`。 |

字段和生成时机沿用 `compile` 与 `board-exec` 中的说明。进入下一步时，用 case 中的交接和实际证据恢复上下文。
