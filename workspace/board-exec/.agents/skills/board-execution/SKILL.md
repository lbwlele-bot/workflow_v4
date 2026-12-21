---
name: board-execution
description: 由 v4 的 Terra High 执行已委派的板级任务，从 case 任务单核对板卡和产物、执行已授权的动作并回传现场证据。
---

# 板级执行

1. 读任务单、本 case 的交接和已有状态。按 [板级执行规则](../../../../.agents/skills/board-exec/SKILL.md) 找匹配的[板卡资料](../../../../../support_level/board_knowledge/README.md)和[工具用法](../../../../../support_level/tools/README.md)。根据任务核对实物身份、要用的产物与哈希、启动介质、远端核归属和允许的操作。
2. 先探测真实板况，再从获准动作中选择当前可执行的一步。依赖早期串口证据时，先确认目标 reader 已就绪，再按板型规则进行已授权的复位。变更状态后重新探测，并按 case 规则更新 `state/ledger.yaml`。
3. 把现场原始输出留在 case 的 `logs/`。分别记录已经确认的启动阶段、运行态及任务判据。板卡、镜像、阶段或授权存在歧义，或者需要扩大动作范围时，在依赖这些前提的操作前停住，回传明确缺项、现场证据和接手方。
