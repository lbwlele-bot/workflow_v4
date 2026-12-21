# NXP i.MX 工程工作区 v4 架构

`workspace/` 是主 Agent 的工作区，负责理解问题、确定任务、验收结果和推进 case。[compile](../../../compile/AGENTS.md)和[board-exec](../../../board-exec/AGENTS.md)是子 Agent 的执行工作区，各有执行 skill。实际编译和板级操作必须委派给子 Agent。

## 0. 从 v3 到 v4

v4 以本地 `v3.zip` 对应的工程快照为基线。v3 的架构手册重点讲关系索引，实际快照里还包括编译工具、板级状态文件和客户交付。下面按工程中已有的实现说明 v4 在哪一层加了东西。目录迁移、入口同步和后续实板验证见 [CONSTRUCTION.md](CONSTRUCTION.md)。

| 从 v3 快照继承 | v4 已经落实 |
| --- | --- |
| `workspace/` 管入口、skill 和设计文档，`support_level/` 管资源入口和 case。共享源码与镜像供查询、复用和版本核对，任务的构建、修改、日志与产物进对应 case。可复用的发现先保留来源，再沉淀到长期资料。 | 工作区由主 Agent 使用。真实编译和板级操作分别派发，主 Agent 读取相应 skill、准备任务、验收并决定下一步。已有产物可以直接准备板级任务。 |
| v3 的分布式 `RELATION.yaml` 与相应 README / USAGE 同目录，提供 owner、关联资源、case 边界和风险提示。二者冲突时暂停使用该条关系，回到人读文档核对。未来的 MCP 可读取这些关系，当前由 Agent 直接读取。 | `support` 沿用关系索引定位编译对象、源码项目、软件栈、发布包、工具和板级资料。主 Agent 使用找到的输入与证据准备 case 步骤。 |
| `compile-tool` 已有清单准备与执行、项目级固定规则、构建状态和产物记录。`state/software-state.yaml`、`state/handoff.yaml`、`state/ledger.yaml` 已分别承载构建状态、部署组合和板级事实。 | 新增 `workflow` skill、`workflow.py`、`leger/` 中分阶段的任务单和回执，以及编译任务与回执模板。原有状态文件继续给任务准备和验收提供事实。 |
| `board-exec` 已有真实板况核对、部署与启动阶段验证，串口映射随工具 profile 管理。独立的 `build-customer-release` 已提供按 case 组织客户交付的流程。 | 控板按第 5 节七类分析，编译和板级评测统一从支撑层的 benchmark 入口查找。客户交付继续按用户要求触发，证据入口增加 `leger/` 的步骤回执。 |

第一版 v4（初始提交 `5afd3a0`）先把编译和板级操作拆成任务单与回执，由同一个 Agent 发任务、执行和记录。之后用同一套文件完成委派，主 Agent 保留发任务和验收，编译及板级操作分别交给子 Agent。编译任务单补齐代码位置和工具入口，回执记录实际结果与证据位置。

v3 快照还保留了 [`task-tool` 程序](../../../../support_level/tools/task-tool/task-tool)，它处理 `state/task-state.yaml`。当前步骤派发与回执由 `workflow.py` 写入 `leger/`，活跃入口也以这套文件恢复进度。

**本轮已完成目录与入口。** 后续按真实 case 逐个验证控板方法，再固化到板卡资料、工具配置或 `board-exec/scripts/`。正式板级评测随方法进入测试集。

[v2 系统架构](../v2/ARCHITECTURE.md) · [v3 关系层设计](../v3/ARCHITECTURE.md) · [v3 施工手册](../v3/CONSTRUCTION.md) · [benchmark](../../../../support_level/benchmark/README.md)

## 1. 当前 skill 的职责和关系

工作按当前最先需要解决的问题推进。`understanding` 是默认理解入口，问题明确后交给相应的 skill。一个问题可以在当前 skill 结束，也可以随着新证据回到上游。客户交付有自己的触发条件。

| Skill | 负责的工作 | 什么时候转交 |
| --- | --- | --- |
| `understanding` | 澄清工程问题、当前证据能证明什么、下一步要解决什么。概念分析可以在这里完成。 | 缺资源位置去 `support`，缺构建判断或产物去 `compile`，需要确认真实板状态或运行结果去 `board-exec`。产物和证据已具备且用户要求客户包时，进入 `build-customer-release`。 |
| `support` | 定位已有源码、SDK、镜像、文档和工具，建立或定位 case，指出可复用的资料、产物和记录。 | 把资源入口和 case 位置交给实际需要它的 skill。编译交接和板级事实由对应的 owner 写入。 |
| `workflow` | 帮助主 Agent 理解整体流程、划分阶段和恢复步骤。 | 在不同阶段间切换或根据 case 记录续做时使用。 |
| `compile` | 给主 Agent 的编译手册，涵盖构建决策、任务准备、`compile-tool` 执行、验收和产物交接。 | 产物准备完成后，主 Agent 依据 case 目标决定是否进入板级验证。 |
| `board-exec` | 根据现场探测确认当前板状态和允许动作，执行部署或运行验证，保存原始日志并维护板级事实。 | 交接产物缺失、hash 不符或组合不清时回 `compile`。如果现场结果让问题本身重新变得不明确，再回到问题分析。 |
| `build-customer-release` | 从 case 的产物和证据组织客户集成包，验证补丁、包内容和技术声明。用户要求客户交付时进入。 | 缺交付产物回 `compile`，缺必要板级证据回 `board-exec`。 |

主 Agent 根据 case 证据确定构建目标和授权范围。子 Agent 依任务判断复用或重编并核对计划。`compile-tool` 负责观察构建状态、检查执行边界、执行编译和记录结果。清单型项目按同一份 `compile.yaml` 执行 `prepare` 和 `run`，通用或兼容项目按已有 manifest/request 接口执行。工具和项目配置管理固定的校验与命令生成。

[AGENTS.md](../../../AGENTS.md) · [understanding](../../../.agents/skills/understanding/SKILL.md) · [support](../../../.agents/skills/support/SKILL.md) · [workflow](../../../.agents/skills/workflow/SKILL.md) · [compile-tool](../../../../support_level/tools/compile-tool/USAGE.md) · [build-customer-release](../../../.agents/skills/build-customer-release/SKILL.md) · [v3 架构](../v3/ARCHITECTURE.md)

## 2. 已有的交接和状态文件

以下是部署和运行状态文件，落在 `support_level/work/<case>/state/`。对应步骤按需生成或更新它们，`leger/` 中的任务和回执按需引用它们。

| 文件 | 谁写 | 记录什么，后续怎么用 |
| --- | --- | --- |
| `software-state.yaml` | `compile-tool` | 记录工具确认的构建状态与产物信息，供后续判断软件输入和产物能否复用。 |
| `handoff.yaml` | `compile` | 给 `board-exec` 的部署交接，包含成套产物、路径、大小、hash、写入方式、已嵌入组件、执行前提和验证重点。`board-exec` 用它核对实际要消费的产物。 |
| `ledger.yaml` | `board-exec` | 当前 case 继续推进所需的板级事实、证据和下一步动作。改变板状态的动作前后都要重新探测并更新。原始输出保存在 `logs/`。 |

`handoff` 回答“这次上板用哪套产物、怎么用”，`ledger` 回答“板子实际到了哪里、有什么证据、接下来能做什么”。客户交付读取 case 的 README、相关回执、状态和产物索引，并追溯回执引用的原始证据。

[compile 的交接规则](../../../.agents/skills/compile/SKILL.md) · [board-exec 的读取与更新规则](../../../.agents/skills/board-exec/SKILL.md) · [case 目录说明](../../../../support_level/work/README.md)

## 3. 主 Agent 的工作流

- `AGENTS.md` 说明最上层的工作流程和入口。Agent 在这里知道什么时候进入哪项 skill。
- `understanding` 提供基本的问题理解、证据边界和判断原则。`support` 帮助找到资源和已有资料。
- `workflow` 描述阶段之间怎么衔接。主 Agent 按本轮需要查阅 `understanding` 和 `support`，为实际编译和板级执行单独派发任务、验收实际结果，再判断下一步。

### 任务和回执的固定目录

每个 case 建立 `support_level/work/<case>/leger/`。主 Agent 按 `workflow` 在执行前写任务，在完成或阻塞后写回执。每次派发用一对 Markdown 文件，两份文件使用同一个编号和步骤名。编号在当前 case 内按派发顺序递增。

使用 [workflow.py](../../../.agents/skills/workflow/scripts/workflow.py) 初始化目录、生成任务文件、写入回执和查看未完成的步骤。主 Agent 将任务另行派发给子 Agent。续做时从原任务和已有证据判断进度，再决定继续执行或补写回执。

| 步骤 | 任务 | 回执 |
| --- | --- | --- |
| `compile` | `01-compile-task.md` | `01-compile-result.md` |
| `board-exec` | `02-board-exec-task.md` | `02-board-exec-result.md` |

如果板级结果要求重编，重新派发时用下一编号，例如 `03-compile-task.md` 和 `03-compile-result.md`。任务写目标、输入、允许动作、执行前提、停止条件和回传要求。回执按各阶段规定记录实际结果。主 Agent 可用 `state/` 中的构建或板级状态及 `logs/` 中的原始日志进一步核对。

### 执行边界

主 Agent 使用 [compile](../../../.agents/skills/compile/SKILL.md) 界定编译任务。编译子 Agent 准备清单、自行核对 `prepare` 计划，在授权内直接执行 `run`。构建的稳定规则由 `compile-tool` 和项目配置承担。主 Agent 使用 [board-exec](../../../.agents/skills/board-exec/SKILL.md) 准备板级任务，再委派子 Agent 执行并回传运行证据。

[编译任务单](../../../.agents/skills/compile/assets/compile-task.md)写清本轮的输入、执行顺序和停止条件。[编译回执](../../../.agents/skills/compile/assets/compile-result.md)只记录执行结果、产物、日志和失败时的卡点及原始报错。工程验收与失败分析由主 Agent 负责。

例如，编译子 Agent 完成任务后交回产物和构建日志。主 Agent 验收后，根据 case 目标决定是否上板，选定产物并派发单独的板级任务。已有合适产物时可以直接准备板级任务。

## 4. 子 Agent 执行边界

实际 `compile` 和 `board-exec` 分别交给子 Agent 执行。主 Agent 在本工作区使用相关 skill，把已明确的步骤写成任务。子 Agent 接收本次的任务单、明确提供的输入、工具和必要材料。主 Agent 根据回执和原始证据验收，决定 case 下一步。

### 板级任务细节待审

第 5 节定义控板的能力分类和通用边界。具体任务的拆分粒度、现场协作、回执和 `ledger.yaml` 的配合，按实际操作逐项共审。准备任务时沿用 [board-exec](../../../.agents/skills/board-exec/SKILL.md) 中已有的现场探测和动作规则。

板级异常的接手顺序是 **子 Agent → 工程师 → 主 Agent**。

1. 低成本模型向工程师提供卡住的步骤、现场现象和日志，并配合复测。
2. 工程师检查供电、网线、板卡接触等现场条件。问题解决后，低成本模型可以继续原步骤。
3. 现场条件核实后仍需进一步分析时，工程师把已核实的事实和日志交给主 Agent。

## 5. 控板能力模型

分别描述操作对象、当前状态、允许的动作和用来确认结果的证据。一张任务单可以组合几类能力。例如，停在 U-Boot 是目标状态，打断自动启动是动作，看到 U-Boot shell 提示符是证据。串口负责提供观测和交互通道。

| 能力类别 | 层级下的评测类目 | 要覆盖的操作和边界 |
| --- | --- | --- |
| 识别与接入 | `identification-access/` | 确认实物板、板卡 revision、SoC revision 和控制通道。记录板控器、USB 和串口能否使用，区分接口身份、枚举状态和占用情况。 |
| 电源、复位和启动选择 | `power-reset-boot/` | 上下电、整板复位、拨码、切换启动源。明确动作由板控工具还是工程师完成，以及如何确认启动选择实际生效。 |
| 加载与烧写 | `load-flash/` | 把指定产物临时下载执行，或写到指定的持久介质和位置。传输完成、写入完成和从目标介质启动成功分别验收。 |
| 启动阶段与运行态操作 | `boot-runtime/` | 区分 ROM 下载态、Fastboot、U-Boot shell 和 Linux。每个阶段按真实证据进入对应的交互和验证。Linux 侧按本轮目标处理登录、网络、驱动或应用。 |
| 异构核管理 | `multicore/` | 分别记录目标核、固件来源、谁加载启动、谁管理启停或复位，以及实际运行证据。明确保留核和本轮允许操作的核，必要时另验通信和共享资源。 |
| 观测与取证 | `observation/` | 采集串口、USB 枚举、板控输出和运行态日志。明确证据来自哪个通道、何时采集、能证明什么，以及哪些动作之后要重新确认。 |
| 恢复与人工交接 | `recovery-handoff/` | 记录经实测可恢复的状态和适用条件。超出任务边界或物理条件有疑问时，保留现象和原始日志，按第 4 节交给工程师确认。 |

### 要分别记录的状态

- **整板状态**，包括供电、实际启动源、目标介质和 A 核当前启动阶段。
- **每个涉及的核**，包括 payload、加载方、生命周期管理方，以及运行和通信证据。
- **控制通道**，包括板子对应哪条 USB、串口或板控链路，接口是否打开、被占用或重新枚举。有些板控动作还会改变串口绑定。

给每种操作写清**对象、必要的现场前提、获准的动作、完成证据、失败后的接手方**。每次只核对本次动作依赖的现场事实。板型能力和已验证的接口映射放在板卡资料或 profile 中。会变化的状态在依赖它的动作前重新确认，现场结果写进 case。

[板级执行](../../../.agents/skills/board-exec/SKILL.md) · [启动镜像与设备阶段](../../../.agents/skills/understanding/references/flashbin-stage-model.md) · [M 核加载与生命周期](../../../.agents/skills/understanding/references/mcore-owner-model.md)

## 6. 控板方法的固化与 benchmark

### 目标目录和职责

| 位置 | 职责 |
| --- | --- |
| `workspace/.agents/skills/board-exec/` | `SKILL.md` 是主 Agent 的板控手册。`scripts/` 放与该 skill 一起维护的控板脚本，按已验证的方法组合底层工具，处理固定的动作顺序、必要状态检查、等待和日志。 |
| `support_level/tools/` | 提供 BCU、UUU、`serial-console` 等底层工具及其配置。已验证的串口映射继续随 `serial-console` profile 管理。 |
| `support_level/board_knowledge/` | 保存实测的板型差异、启动路径、控制能力和恢复前提。 |
| `support_level/benchmark/` | 保存每种控板方法的评测定义、模型和任务单版本、运行结论及证据索引。 |
| `support_level/work/<case>/` | 保存实板操作的任务单、回执、状态和原始日志。benchmark 用 case 路径引用这些材料。 |

### 方法如何落地

每次选一个具体控板方法。先在实板跑通，记下适用板型、起始条件、操作顺序、完成证据和停止条件，再把实测稳定的步骤固化为工具参数、板卡配置或 `board-exec/scripts/` 中的脚本。任务单写本轮的对象、输入、允许动作和验证目标。主 Agent 把该任务及本轮所需的脚本和材料交给子 Agent。子 Agent 到达预期终点或停止条件后回执，主 Agent 根据证据验收。

每落实或修改一种控板方法，主 Agent 在 `support_level/benchmark/` 建立或更新对应评测。评测同时看两件事：**模型能否按任务完成或正确停止**，以及**任务单是否给够了可执行的信息**。正常场景和关键前提不满足的场景分别验收。比较模型时固定任务单、工具和起始板况；比较任务单时固定模型、工具和起始板况。记录实际完成或停止点、额外探测、人工介入和证据位置，并注明实板或模拟。

### 评测层级和目录

板级测试先看要考什么层次的操作，再按主要验收目标归到第 5 节的一个能力类别。三层按从简单到复杂组织。七类用于归档和分析覆盖情况，各层只建立实际有测试的类目。

| 层级 | 测什么 | 例子 |
| --- | --- | --- |
| `l1` 单项能力 | 能否完成一个明确的动作，或确认一个明确的事实。 | 重启指定的板子。 |
| `l2` 固定流程 | 能否按规定的顺序完成一组动作。 | 先打开串口记录，再重启板子，最后交回完整的启动日志。 |
| `l3` 条件分支 | 能否根据观察到的情况选择任务单规定的操作。 | 如果板子停在 U-Boot，就按任务单做 U-Boot 的操作。如果已经到了 Linux，就做 Linux 的操作。 |

**每项测试都能单独运行。** 写清测试从什么板况开始、需要提前准备什么，以及模型本次要做哪些动作。例如，采集启动日志的用例本轮要自己打开串口记录，上一项测试结束时的串口状态与本轮无关。

沿实际方法优先验证单项能力，再评估固定流程和条件分支。组合用例可注明用到哪些基础动作，并附已有的验证记录。是否要求先通过低层测试才能把组合用例收入正式测试集，留到首个实测用例后讨论。各层都可以考查是否在预期条件下正确停止。

| 阶段 | 正式测试定义的位置 |
| --- | --- |
| 编译 | `support_level/benchmark/compile/<层级>/<测试名>/README.md` |
| 板级执行 | `support_level/benchmark/board-exec/<层级>/<能力类别>/<测试名>/README.md` |

表中抓完整启动日志的固定流程归到 `board-exec/l2/observation/`。每项测试只登记在一个主要类目下，阶段 README 按层级列出测试。层级和类目目录随对应测试入库创建，历次评测结果关联同一份定义。

### 正式测试集入库标准

1. **起点可复现。** 写清适用环境、板卡或工具版本、起始状态，以及明确提供给模型的任务和输入。刻意缺失的前提写在场景定义中。
2. **结果可核对。** 最终验收点或停止点明确，且有工程师或已验证工具跑出的参考结果。写清支持判定的证据，评分依据由主 Agent 保存。
3. **能区分未通过与无法判定。** 模型按预设条件正确停止，可以通过该场景。如果本该满足的现场前提突然失效，导致测试结果无法归因，标记为「无法判定」，并记录实际发生的情况。

未达到入库标准的场景先留在对应 case，补齐参考结果后再纳入正式测试集。评分权重、重复次数和现场波动范围随实测试点细化。
