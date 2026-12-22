# work

这里放当前和历史 case 的完整过程记录。

基本规则：

- 一个 case 一个目录，目录名统一用 `<日期-芯片-问题>`
- 每个 case 都建立 `leger/`，集中存放步骤任务和回执
- 不要把不同问题混进同一个 case
- 不要只留最终产物，过程也要保留

每个 case 目录至少应覆盖这些内容：

- 目标、输入版本和成功判据
- 关键执行步骤和中间结论
- 串口、命令输出、抓取文件等原始日志
- 生成的产物、补丁、脚本、配置和交接材料

推荐最小结构：

- `README.md`：case 概要、输入、关键步骤、结论、交付项索引
- `leger/`：`<编号>-<步骤>-task.md` 和 `<编号>-<步骤>-result.md`，同一步使用同编号，步骤名用 `compile` 或 `board-exec`
- `records/`：过程记录、步骤笔记、命令线索
- `logs/`：串口日志、运行日志、原始抓取
- `artifacts/`：镜像、补丁、脚本、配置、打包结果
- `state/`：跨阶段执行时的最小状态实例

按 [workflow](../../workspace/.agents/skills/workflow/SKILL.md) 初始化 `leger/` 并发任务。主 Agent 派发时记录目标和范围，验收时记录结论和已明确的下一步。编译 Agent 开跑前保存清单，执行时把原始输出持续写到 `logs/compile/`。突然中断时，从未配对的任务、清单、日志和工具状态恢复。README 只作导航。每次新派发使用下一个编号，回执沿用本次任务的编号和步骤名。

## 交接记录怎么写

从项目根目录运行 `workflow.py`。`CASE` 是已有的 case 目录，`TASK_BODY.md` 和 `RESULT_BODY.md` 是准备好的正文。也可以用 `-` 从标准输入读正文。

```sh
python3 workspace/.agents/skills/workflow/scripts/workflow.py init CASE
python3 workspace/.agents/skills/workflow/scripts/workflow.py status CASE
python3 workspace/.agents/skills/workflow/scripts/workflow.py issue CASE compile TASK_BODY.md
python3 workspace/.agents/skills/workflow/scripts/workflow.py record CASE 01-compile-task.md RESULT_BODY.md
```

`issue` 返回实际生成的任务文件名。主 Agent 用这个任务文件把实际编译或板级执行委派给子 Agent，收到结果后把它作为 `record` 的任务文件名。板级步骤的阶段名使用 `board-exec`。

## 状态文件

`state/` 按实际工作启用，常见文件包括：

- `software-state.yaml`：由 `compile-tool` 生成，记录已确认的构建状态和产物
- `handoff.yaml`：由 `compile` 生成或更新，描述交给 `board-exec` 消费的产物、前提和验证重点
- `ledger.yaml`：由 `board-exec` 生成或更新，记录当前 case 继续推进所需的最小动态事实

如果后续需要给客户生成交接包，应该能仅依赖这个 case 目录还原过程并整理交付内容。

用 case 做 [benchmark](../benchmark/README.md) 时，实际任务、回执以及原始日志放在本 case 目录。评测定义和结论放在支撑层的 `benchmark/`，用 case 路径引用这些材料。
