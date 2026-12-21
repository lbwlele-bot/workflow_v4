---
name: compile
description: 主 Agent 处理 NXP i.MX 编译、打包和产物复用的入口。用于确定构建对象与依赖，准备并委派编译任务，验收 compile-tool 的结果并交接产物。
---

# 编译手册

主 Agent 在本工作区使用本 skill，完成编译目标判断、资源核对、任务派发、验收和交接。实际编译步骤必须委派子 Agent，在 Ubuntu 主机上通过 [compile-tool](../../../../support_level/tools/compile-tool/USAGE.md) 运行。`leger/*-compile-task.md` 记录本轮要执行的具体事项。

## 准备本轮编译任务

用 [编译任务模板](assets/compile-task.md) 交付本轮已经确定的内容：

- **本轮目标和范围**：构建对象、本轮意图及理由、允许构建的组件或 job、期望产物。把会影响产物身份的关键选择写清，包括依赖组件需要重编还是只能作为已确认输入。
- **源码和输入位置**：给出实际源码仓库或工作区的路径和 ref，以及使用的补丁、配置、固定输入或上游产物。区分共享源码基线与 case 内受控构建位置。工具链和其他固定信息若已由项目模板指定，引用模板即可。
- **工具入口**：优先给出 case 内现有 `compile.yaml`，或者给出项目的 `COMPILE_CHECKLIST.yaml` 路径、本次清单写到哪里，以及需要填入的值。走通用或兼容路径时，给出已准备好的 manifest/request 或明确的操作手册和本轮获准的参数、命令及范围。
- **执行顺序与回传**：写清每一步以什么条件继续、什么情况要停、预期产物和日志放哪。工程验收和是否准备部署交接由主 Agent 判断。

通过 `support` 找资源。决策还没收敛时，先读 [编译任务准备](references/planning.md)，确认对象、源码与最小依赖。需要扩大构建范围、换版本或改源代码时，先重新明确任务范围。

## 编译任务的执行要求与验收

1. **核对输入。** 对照源码位置、版本、配置和输入产物。路径转录和清单填值出错时，可以按任务纠正。补丁按已确认的方式应用。发现缺少必要输入，或需要改变源码、配置、目标和产物身份时，记下缺项并重新判断本轮计划。
2. **按已指定的编译入口准备。** 已有清单时使用该清单。根据项目模板建清单时，只填本轮允许的值和意图。公共清单的原始命令、环境、执行目录、隔离、内部 manifest/request 和固定产物规则由工具与项目配置生成。
3. **先 `prepare`，再执行 `run`。** 子 Agent 运行 `prepare` 后回传计划。主 Agent 核对组件与输入是否符合任务范围，并在 commentary 向用户完整展示受约束参数、实际命令、工作目录和环境变量，再由子 Agent 执行 `run`。这一步的展示无需逐次等待确认。请求或受约束的输入有变化时重新 `prepare` 并展示。工具阻断时，主 Agent 根据回传信息核对实际输入。
4. **收取回执，核对产物。** 子 Agent 按 [编译回执模板](assets/compile-result.md) 返回执行结果。主 Agent 写同编号的 `*-compile-result.md`，结合工具输出和实际产物验收，再决定是否需要补做、重编或进入板级步骤。

所有真实构建统一走 `compile-tool`。源码阅读、依赖分析和编译规划按相应资料完成。固定的编译规则由 `COMPILE_CHECKLIST.yaml`、`COMPILE_POLICY.yaml`、`COMPILE_PROFILE.yaml` 或工具逻辑承载。工具阻断的风险参数以命中的 `COMPILE_POLICY.yaml` 为准；公开清单通过 `prepare` 完成检查，通用或兼容请求通过 `requirements` 查看规则。OEI 和 imx-mkimage 的 silicon revision 必须由用户明确给出，并在执行命令中使用相同的 `REV`。

## 选择工具入口

| 路径 | 执行方式 |
| --- | --- |
| 项目公开清单 | OEI、ATF、通用/RTE U-Boot、OP-TEE、SMFW、imx-mkimage 使用 `records/compile/<project>/compile.yaml`。对同一份清单执行 `compile-tool prepare` 和 `compile-tool run`，状态评估和内部 manifest/request 由工具处理。 |
| M SDK 公开清单 | `records/compile/m_freertos_sdk/compile.yaml`。只按任务填写 SDK 包、编译器、具名 job 和意图。工具选择 backend，源码构建发布同源 ELF 和 BIN，预编译导入按工具合同校验、复制和发布。 |
| 通用或兼容路径 | Linux、Zephyr、A55 RTOS 及旧 flashbin 深度模式按任务提供的 manifest/request 执行。读 [高级与兼容编译路径](references/advanced-build.md) 获取状态评估、源码获取和路径规则。 |

多项目 `flash.bin` 按任务明确的 producer 顺序执行，consumer 引用同一个 case 中成功 producer 的具名产物。固定固件、M 核 payload、recipe 输入及已知不易处理的项目动作由工具和对应规则校验。组合或依赖不匹配时，按已确认的范围处理。若必须另编组件或换 recipe，先记下当前结果，再准备新任务。

例如从项目根目录运行同一份已填清单：

```sh
support_level/tools/compile-tool/compile-tool prepare <清单路径>
support_level/tools/compile-tool/compile-tool run <清单路径>
```

## 回执与部署交接

回执只写执行结果、已有产物和原始日志路径。失败或阻塞时，再写停在哪一步和一条工具报错或缺项。成功表示本次约定的工具步骤跑完，工程验收由主 Agent 完成。`state/software-state.yaml` 由工具生成和更新。主 Agent 需要核对源码、输入身份或产物时，读取工具状态、清单或原始日志。工具没有单独落盘时，把本轮需要留存的输出保存到 case 的 `logs/`。

已明确上板、且部署组合齐备时，在 case 下按原有规则写 `state/handoff.yaml`。它描述 `producer`、`artifacts` 的路径/大小/hash、`consumption` 的写入目标和 `embedded_in` 关系、`target_step`、`preconditions` 与 `verification_focus`。一份 handoff 表示同一套已确认的部署组合。板上实际状态由 `board-exec` 现场确认。主 Agent 依据回执决定下一步是否上板。

通过 [workflow](../workflow/SKILL.md) 记录同编号的回执。从项目根目录调用：

```sh
python3 workspace/.agents/skills/workflow/scripts/workflow.py record <case目录> <本轮compile任务文件名> <回执正文>
```

## 派发编译任务

主 Agent 先用本 skill 决定编译方式和范围，再启动编译子 Agent。按[编译任务模板](assets/compile-task.md)交付任务单，以及实际可读的源码、输入、工具入口和必要材料。可重复的检查和容易出错的项目操作交给 `compile-tool` 或项目配置。子 Agent 按任务运行，结束或阻塞时提交简短回执。主 Agent 根据回执判断要读哪些状态和日志，再完成验收、排查和部署交接。
