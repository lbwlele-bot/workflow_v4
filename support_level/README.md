# support_level

这里放 NXP i.MX 工作区的支撑资源和案例。

当前目录：

- `Image/`
- `SoC_material/`
- `board_knowledge/`
- `code_assets/`
- `compile_targets/`
- `release_packages/`
- `software_stacks/`
- `tools/`
- `benchmark/`
- `linux_document/`
- `toolchain/`
- `firmware/`
- `to_absorb/`
- `work/`

说明：

- `code_assets/` 放长期保留的代码资产，下面再分 `projects/` 和 `workspaces/`
- `compile_targets/` 放编译对象入口，由 `compile` owner
- `software_stacks/` 放跨项目的软件栈 / 软件线说明，例如 `RTE` 与 LF 家族、启动镜像内容差异
- `release_packages/` 放不可通过 Git 切版本的厂商 release 包，例如 `m_freertos_sdk` 和 `SCFW`
- `firmware/` 放 DDR firmware、AHAB 等固定二进制输入
- `board_knowledge/` 放板级操作时已经被实测证明、后续可复用的知识
- [`tools/`](tools/README.md) 放主机侧工具，长期形态是 `工具目录 + USAGE.md + 程序本体`
- [`benchmark/`](benchmark/README.md) 放编译和板级评测定义、运行结论及 case 证据索引
- `to_absorb/` 放待归纳的高价值信息，保留来源 case，后续再决定吸收到哪一层
- [`work/`](work/README.md) 放 case 的任务、回执、日志、产物和临时修改。每个 case 的步骤交接放在 `leger/`
- `toolchain/`、`firmware/`、`release_packages/` 可在各自目录下补最小 README 作为入口

控板方法先在 [case](work/README.md) 实测，已验证的板型事实写进 [board_knowledge/](board_knowledge/README.md)。稳定动作通过底层工具、配置或 [board-exec](../workspace/.agents/skills/board-exec/SKILL.md) 的 `scripts/` 复用，再建立对应的板级评测。原始日志和产物保存在 case。

这里的文档主要负责：

- 这层里有什么
- 它们放在什么位置
- 该进哪一层 README 或 `USAGE.md`

文档分工：

- 每一层目录下的 `README.md` 负责说明这一层里有什么、怎么分布、该往哪一层继续走
- 每个代码项目、manifest、release 包或具体工具旁边的 `USAGE.md` / `README.md` 负责操作手册

如果目标涉及 `RTE`、`Real-Time Edge` 或其他跨项目软件线，先进入 `software_stacks/`。
如果已经明确要看某个代码项目或 manifest，再去项目目录旁边读取 `USAGE.md`。
如果目标是不可切版本的 release 包，进入 `release_packages/`。

当前已收成长期代码项目 / manifest 的资产，简要包括：

- `imx-atf`
- `imx-mkimage`
- `imx-oei`
- `imx-optee-os`
- `imx-sm`
- `linux-imx`
- `mcuxsdk-core`
- `mcuxsdk-manifests`
- `meta-real-time-edge`
- `real-time-edge-linux`
- `real-time-edge-uboot`
- `uboot-imx`
- `android`
