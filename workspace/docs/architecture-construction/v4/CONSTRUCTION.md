# NXP i.MX 工程工作区 v4 施工方案

本方案以 [v4 架构](ARCHITECTURE.md) 第 0 节记录的 v3 工程快照为起点。已有的关系索引、编译工具、case 状态文件和客户交付继续使用。已落地的任务单、回执和子 Agent 分工沿用。第一阶段完成 benchmark 迁移与入口同步，第二阶段按实际 case 逐项推进。

## 1. 本轮施工前的状态与目标

| 项目 | 现状 | 施工后的落点 |
| --- | --- | --- |
| Benchmark | `workspace/benchmark/` 有 `README.md` 和 `TEMPLATE.md`。几个入口已指向该目录。 | 迁到 `support_level/benchmark/`，分 `compile/` 和 `board-exec/`。两者先按层级组织，板级再在各层下按主要验收目标归类。 |
| 控板脚本 | `board-exec/` 已有 `SKILL.md`。底层工具在 `support_level/tools/`。 | 控板方法的编排脚本随首个方法新增到 `workspace/.agents/skills/board-exec/scripts/`，继续使用已有底层工具。 |
| 支撑层入口 | `support_level/README.md` 介绍工具、板级知识和 case。 | 补上板控方法如何固化、benchmark 入口以及原始证据的落点。 |
| 实板记录 | 每个 case 使用 `leger/`、`logs/`、`records/`、`artifacts/` 和 `state/`。 | 实际任务、回执、状态和原始日志按既有 case 结构落盘，供方法验证与评测引用。 |

## 2. 第一阶段　落实目录和入口

已完成。原目录只有说明和模板，两份文档已迁到支撑层并更新链接。新目录已有编译和板级两个入口，按各阶段的三层索引查找。

1. **迁移 benchmark。** 核对源目录和目标目录，搬迁已有 `README.md`、`TEMPLATE.md` 及评测记录。目标有同名内容时，先对照两份内容，再整理成一份。修正搬迁文件指向 case、架构和模板的相对链接，再清理旧目录。
2. **建立阶段入口和层级索引。** 为 `compile/` 和 `board-exec/` 建目录，入口 README 先列 `l1`、`l2`、`l3` 三层。板级入口引用架构第 5 节的七类定义，各层的类目目录随实际用例入库创建。模板记录层级、板级用例的主要验收类别、起始状态和准备事项、参考 case、预期结果和判定证据。组合用例可以附上所用基础动作的已有验证记录。
3. **更新工程入口。** 按下表逐项同步。文档中的目标路径以 [架构](ARCHITECTURE.md) 为准。板控脚本的目录约定在这一阶段写清，首个脚本随实际方法落地。
4. **调整 Git 跟踪规则。** 让 `.gitignore` 跟踪这份 `CONSTRUCTION.md`、新 benchmark 目录下的评测 Markdown 和 `board-exec/scripts/` 中的项目脚本、相应测试。原始日志和 case 产物继续通过 `support_level/work/<case>/` 的既有规则管理。

| 需要更新的入口 | 改动内容 |
| --- | --- |
| 根 `README.md`、`workspace/AGENTS.md`、`workspace/docs/README.md`、`workspace/docs/architecture-construction/README.md` | 改用 `support_level/benchmark/`，补齐 v4 架构与施工方案入口，说明 workspace 中板控脚本的所属位置。 |
| `workspace/.agents/skills/board-exec/SKILL.md` | 说明主 Agent 怎样从控板能力选方法、找到同目录脚本、准备任务和验收。评测入口指向支撑层。 |
| `workspace/.agents/skills/workflow/SKILL.md` | 更新方法固化后的 benchmark 入口。按原有工作流编号记录任务和回执。 |
| `workspace/.agents/skills/support/SKILL.md`、`support_level/README.md` | 给出 benchmark 的资源入口，明确板卡资料、底层工具、板控脚本、评测和 case 的落点。 |
| `support_level/board_knowledge/README.md`、`support_level/tools/README.md` | 提供板卡实测结论和底层工具到 `board-exec` 方法的查找路径。板型能力、串口映射和工具用法继续由各自资料管理。 |
| `support_level/work/README.md`、迁移后的 benchmark 说明及模板 | 更新双向引用。Case 提供实际任务、回执和原始证据，benchmark 记录场景、模型配置和结果。 |

**这一阶段的验收**：从根 README、`AGENTS.md`、`support_level/README.md`、`board-exec` 和 case 说明都能沿链接找到新 benchmark。两个阶段入口均先展示三层定义，已入库的板级测试路径按「层级／能力类别」组织。核对迁移前后的文件和 Git 跟踪规则，确认评测文档可跟踪、case 的原始日志和产物按预期被忽略。

## 3. 第二阶段　逐个实测并固化控板方法

待选择首个方法和目标板。

每次选定一个具体方法和目标板，先确定评测层级，再按主要验收目标归类。沿实际方法优先验证单项能力，再评估固定流程和条件分支。

1. **先在真实 case 验证。** 记下目标板和起始状态、使用的工具、操作顺序、允许动作、实际完成证据和停止条件。需要人处理的环节同时记入，例如物理上电或拨码。原始记录放到 `support_level/work/<case>/`。
2. **再确定固化位置。** 已验证的板型差异和接口映射落到 `board_knowledge/` 或对应工具 profile。已有底层工具能完成的步骤用它原有的命令。需要把多步操作固定下来的方法，在 `board-exec/scripts/` 新增脚本，并在对应说明中写清调用方式、输入、结果和退出语义。
3. **把脚本接到实际任务。** 主 Agent 在任务单指定适用板卡、输入、脚本入口、允许动作及停止条件，给子 Agent 提供本轮需要的材料。子 Agent 返回实际完成或停止点与日志路径。遇到物理条件问题时由工程师确认，现场确认后仍需深入分析则交主 Agent。
4. **跑对应 benchmark。** 按 `support_level/benchmark/board-exec/<层级>/<能力类别>/<测试名>/` 保存评测定义和结果，更新板级层级索引。每项测试只在一个主要类别下登记。按用例声明的起始状态和准备事项单独运行，复用动作通过工具或脚本完成。正常场景看能否完成，预期阻塞场景看能否正确停下。阻塞可以用工具模拟或既有日志验证，并标明证据类型。固定其他条件分别比较模型和任务单，记录额外探测与人工介入。

**每个方法的验收**：有可追溯的实板参考 case、明确的适用条件与停止点、可复用的工具配置或脚本入口，以及能被主 Agent 验收的回执。评测满足架构的三项入库标准后才登记进正式测试集。待补证据的测试保留在 case，运行中因现场异常而无法归因的结果标为「无法判定」。

## 4. 后续实板试点要确认的事项

- 首个方法的目标板、启动状态、超时、人工操作、脚本输入和完成证据由对应 case 确定。
- 正式测试按架构的三项标准入库。低层验证是否另设为入库条件，留到首个实测用例后讨论。
