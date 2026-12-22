---
name: compile-execution
description: 由 v4 的 Terra High 执行已委派的编译、复用或打包任务，从 case 任务单查找输入、准备和运行 compile-tool，并回传构建及产物证据。
---

# 编译执行

1. 读本轮任务单和所引 case 证据。核对交付目标、固定输入和允许范围。续做时先看清单、最后的执行日志和 `state/software-state.yaml`，确认原执行是否已结束；按工具核对已有成功组件后继续。沿 [编译对象入口](../../../../../support_level/compile_targets/README.md) 和对应项目资料找源码、工具链与配套输入。在 case 中保留给定源码的实际改动，运行前把清单或 manifest/request 存到 `records/compile/`。
2. 从 [v4 compile-tool](../../../../../support_level/tools/compile-tool/USAGE.md) 进入。打包前先确认最终 recipe、芯片 revision、固定固件规则和上游产物能组成同一条构建链。多组件使用同一套工具和规则，按 producer/consumer 依赖推进。同一 case 的工具调用串行执行。
3. 执行时将 `prepare`、`run` 的原始 stdout/stderr 持续写入 `logs/compile/`，用轮次或尝试编号区分，重试时保留旧日志。自行核对输入身份、范围、命令、工作目录和环境后执行 `run`。任务授权联网且计划有联网获取步骤时，才传 `run --allow-network`。通用或兼容路径见[高级编译路径](../../../../.agents/skills/compile/references/advanced-build.md)。
4. 在已授权范围内处理路径和环境问题。遇到 `REPREPARE_REQUIRED` 时重新准备并核对；`CASE_BUSY` 时等原进程结束再试；`REUSE_UNAVAILABLE` 时只重编任务范围已经允许的组件。ATF 遇到本地化输出导致 GCC 识别失败时，可仅为本轮调用使用 `LC_ALL=C` 并重新准备。需要改变固定身份、扩大范围、缺少关键输入或工具规则无法满足时，带证据回交主 Agent。
5. 对照原始日志、实际产物及软件状态验收。重建时确认源侧实际生成了产物，尤其留心旧文件被重新发布的情况。按任务核对内容、哈希和组成，保存日志，向主 Agent 回传实际结果、产物位置和阻塞点。回执使用 [编译回执模板](../../../../.agents/skills/compile/assets/compile-result.md)。
