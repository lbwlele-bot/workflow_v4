# NXP i.MX 工程工作区 v4 架构

v4 的当前工作方式是由单个 Agent 按 `workflow` 拆分步骤、执行任务并写回执。多 Agent 和模型分工在第 4 节。

## 1. 当前 skill 的职责和关系

工作按当前最先需要解决的问题推进。`understanding` 是默认理解入口，问题明确后交给相应的 skill。一个问题可以在当前 skill 结束，也可以随着新证据回到上游。客户交付有自己的触发条件。

| Skill | 负责的工作 | 什么时候转交 |
| --- | --- | --- |
| `understanding` | 澄清工程问题、当前证据能证明什么、下一步要解决什么。概念分析可以在这里完成。 | 缺资源位置去 `support`，缺构建判断或产物去 `compile`，需要确认真实板状态或运行结果去 `board-exec`。产物和证据已具备且用户要求客户包时，进入 `build-customer-release`。 |
| `support` | 定位已有源码、SDK、镜像、文档和工具，建立或定位 case，指出可复用的资料、产物和记录。 | 把资源入口和 case 位置交给实际需要它的 skill。编译交接和板级事实由对应的 owner 写入。 |
| `workflow` | 拆分和交接具体步骤，明确每一步的输入、执行边界和返回结果。 | 在 `compile`、`board-exec` 等步骤间切换，或从 case 记录恢复进度时使用。 |
| `compile` | 确定目标运行链路、编译对象和依赖，准备或复用构建产物。实际编译通过 `compile-tool` 执行。 | 缺资源回 `support`。明确要上板且部署产物齐备时，写 `handoff.yaml` 给 `board-exec`。 |
| `board-exec` | 根据现场探测确认当前板状态和允许动作，执行部署或运行验证，保存原始日志并维护板级事实。 | 交接产物缺失、hash 不符或组合不清时回 `compile`。如果现场结果让问题本身重新变得不明确，再回到问题分析。 |
| `build-customer-release` | 从 case 的产物和证据组织客户集成包，验证补丁、包内容和技术声明。用户要求客户交付时进入。 | 缺交付产物回 `compile`，缺必要板级证据回 `board-exec`。 |

现有 `compile-tool` 负责观察软件构建状态、检查执行边界、执行编译和记录结果。`compile` 根据证据判断编什么、是否重编。v3 的 `RELATION.yaml` 提供对象、owner 和关联资源的索引，具体工程说明由对应 README / USAGE 承担。

[AGENTS.md](../../../AGENTS.md) · [understanding](../../../.agents/skills/understanding/SKILL.md) · [support](../../../.agents/skills/support/SKILL.md) · [workflow](../../../.agents/skills/workflow/SKILL.md) · [compile-tool](../../../../support_level/tools/compile-tool/USAGE.md) · [build-customer-release](../../../.agents/skills/build-customer-release/SKILL.md) · [v3 架构](../v3/ARCHITECTURE.md)

## 2. 已有的交接和状态文件

以下是部署和运行状态文件，落在 `support_level/work/<case>/state/`。对应步骤按需生成或更新它们，`leger/` 中的任务和回执按需引用它们。

| 文件 | 谁写 | 记录什么，后续怎么用 |
| --- | --- | --- |
| `software-state.yaml` | `compile-tool` | 记录工具确认的构建状态与产物信息，供后续判断软件输入和产物能否复用。 |
| `handoff.yaml` | `compile` | 给 `board-exec` 的部署交接，包含成套产物、路径、大小、hash、写入方式、已嵌入组件、执行前提和验证重点。`board-exec` 用它核对实际要消费的产物。 |
| `ledger.yaml` | `board-exec` | 当前 case 继续推进所需的板级事实、证据和下一步动作。改变板状态的动作前后都要重新探测并更新。原始输出保存在 `logs/`。 |

`handoff` 回答“这次上板用哪套产物、怎么用”，`ledger` 回答“板子实际到了哪里、有什么证据、接下来能做什么”。客户交付目前直接读取 case 的 README、状态、产物索引和支撑结论的记录。

[compile 的交接规则](../../../.agents/skills/compile/SKILL.md) · [board-exec 的读取与更新规则](../../../.agents/skills/board-exec/SKILL.md) · [case 目录说明](../../../../support_level/work/README.md)

## 3. 当前的单 Agent 工作流

- `AGENTS.md` 说明最上层的工作流程和入口。Agent 在这里知道什么时候进入哪项 skill。
- `understanding` 提供基本的问题理解、证据边界和判断原则。`support` 帮助找到资源和已有资料。
- `workflow` 描述一个步骤怎么结束、下一步怎么接。切换前明确本步目标、输入、允许动作、前提和所需证据。结束后记录执行结果、产物或日志的位置，再判断接下来做什么。

### 任务和回执的固定目录

每个 case 建立 `support_level/work/<case>/leger/`。主 Agent 按 `workflow` 在执行前写任务，在完成或阻塞后写回执。每次派发用一对 Markdown 文件，两份文件使用同一个编号和步骤名。编号在当前 case 内按派发顺序递增。

使用 [workflow.py](../../../.agents/skills/workflow/scripts/workflow.py) 初始化目录、派发任务、写入回执和查看未完成的步骤。续做时从原任务和已有证据判断进度，再继续执行或补写回执。

| 步骤 | 任务 | 回执 |
| --- | --- | --- |
| `compile` | `01-compile-task.md` | `01-compile-result.md` |
| `board-exec` | `02-board-exec-task.md` | `02-board-exec-result.md` |

如果板级结果要求重编，重新派发时用下一编号，例如 `03-compile-task.md` 和 `03-compile-result.md`。任务写目标、输入、允许动作、执行前提和完成判据。回执写实际结果、产物或证据路径，以及仍未解决的问题。构建状态、部署组合和板级事实通过 `state/` 中的文件引用，原始日志通过 `logs/` 中的文件引用。

### 执行边界

编译任务由 Agent 落实到现有 `compile.yaml` 或 manifest/request。Agent 用任务范围核对 `compile-tool prepare` 的实际命令和组件，再执行 `run`。`compile-tool` 校验工具输入和实际构建状态，编译回执引用这些结果。板级执行按任务中的验证目的和允许动作推进，用部署组合核对产物，用现场探测确认前提。步骤需要超出既定范围时，主 Agent 先根据已有证据确定新任务。

例如，同一个 Agent 完成编译后，先记录产物和构建日志。如果 case 还需要上板，它再选定产物、明确验证目标，并按 `workflow` 切到 `board-exec`。如果已有合适的产物，可以直接准备板级步骤。板级结果写回同一个 case，供后续分析继续使用。

## 4. 后续多 Agent 规划

先用单 Agent 走通交接，再考虑把已明确的编译和板级步骤分别交给低成本 Agent。未来由主 Agent 通过 `workflow` 下发任务并接收执行结果。编译产物可以作为板级任务的输入，板级任务的验证目标和允许动作由主 Agent 在交接时明确。

规划中的板级异常处理顺序是 **低成本模型 → 工程师 → 高级模型**。

1. 低成本模型向工程师提供卡住的步骤、现场现象和日志，并配合复测。
2. 工程师检查供电、网线、板卡接触等现场条件。问题解决后，低成本模型可以继续原步骤。
3. 现场条件核实后仍需进一步分析时，由工程师决定是否请高级模型介入，并把已核实的事实和日志交给它。

后续用实际工程任务检验两个执行 Agent 需要的上下文和跨步骤证据。低成本 Agent 的 benchmark 覆盖按要求完成动作、抓齐日志，以及在板级异常时提供可用于现场排查的信息并配合复测。选题、评分和通过标准随试点确定。
