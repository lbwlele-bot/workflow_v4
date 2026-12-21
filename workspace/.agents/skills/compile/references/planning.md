# 编译任务准备

主 Agent 用本页和 [compile](../SKILL.md) 界定[编译任务](../assets/compile-task.md)的目标和范围。子 Agent 按任务核对构建对象与最小依赖，并读取对应项目说明确认参数。

## 什么时候进入 compile

本页用于界定任务，也用于子 Agent 准备具体构建方案。纯源码阅读和构建规划可以在这里结束。

适用问题：

- 这次到底要准备哪类产物
- 这次到底属于哪个编译对象
- 这条运行链路最小需要哪些依赖
- 哪些共享基线或固定输入可以直接使用，哪些必须重编
- 这次应该进入哪个编译对象说明，以及后续哪些项目 `USAGE.md`

不适用问题：

- 资源放在哪
- 固定输入从哪来
- 工具链 / 固件 / SDK 目录怎么找
- 板子当前是什么状态、接下来能不能烧写/启动/登录

这些边界分别交给：

- `support`
- `board-exec`

---

## 先判断运行链路和编译对象

第一步不是跑命令，而是先理运行链路：

1. 哪些 CPU / 固件阶段会参与运行
2. 它们的先后关系和依赖关系是什么
3. 为让这条链路成立，最小需要准备哪些依赖
4. 哪些共享基线或固定输入可以直接使用，哪些必须重编

不要一上来就编整套；先收敛最小依赖集合。
也不要默认复用旧 `work/` 里的产物；
除非已经非常清楚那些产物的来源、版本、配置和生成过程都可控，
否则按需要重建，或回到共享基线重新出产物。

### 常见编译对象

- `flashbin`
- `linux`
- `m_freertos_sdk`
- `zephyr`
- `a55_rtos`

### 进入编译对象前必须钉死的守门项

- 当前软件栈 / 版本分支
- 打包目标
- 最终期望产物类别
- 工具链归属划分

这些字段属于跨项目构建身份。
如果这里没钉死，后面就不要让具体对象开始编。

如果当前软件栈是 `RTE 3.3`、`RTE 3.4`、`Real-Time Edge`
这类跨项目软件线，先进入
`support_level/software_stacks/rte.md`。
不要直接跳到 `imx-atf`、`imx-sm`、`U-Boot` 或 `linux`
单个项目文档里推断整条 RTE 链路。

### 先只保留到“编译对象 + 最小依赖集合”这一层

`compile` 先判断这次属于哪个编译对象，
以及通常会涉及哪些依赖，
不在这里直接展开具体构建配方。

例如：

- `flashbin`
  常见会涉及 `mkimage`、`ATF`、`U-Boot`、`OP-TEE`、`OEI`、`SMFW`、firmware、必要时 `M` 核 payload
- `linux`
  常见会涉及 Linux 源码项目、toolchain、必要时板级与打包边界
- `m_freertos_sdk`
  常见会涉及 SDK 发布包、`arm-none-eabi` 工具链、必要时再回看 `mcuxsdk` 源码资产
- `zephyr`
  常见会涉及 `zephyr-workspace` 工作区、`zephyr-sdk`、必要时回看板级边界
- `a55_rtos`
  常见会涉及 `heterogeneous-multicore` 主对象，以及同工作区里的 `zsdk` / `mcuxsdk` 联动输入

这里的目标只是决定：

- 这次属于哪个编译对象
- 最小依赖集合是什么
- 哪些只是依赖输入
- 哪些才是这次真正该进入的对象或项目

---

## 决定依赖集合后怎么下沉

一旦编译对象已经确定，`compile` 自己就不继续展开具体做法，
而是先把任务下沉到对应编译对象说明。

下沉规则：

- 资源位置、目录归属、固定输入位置
  先回 `support`
- 跨项目软件栈身份，例如 `RTE`
  先进入 `support_level/software_stacks/<stack>.md`
- 编译对象一旦确定
  先进入 `support_level/compile_targets/<target>/README.md`
- 某个源码项目随后被纳入本次范围
  再进入 `support_level/code_assets/projects/<project>/USAGE.md`
- 某个工作区被纳入本次范围
  进入 `support_level/code_assets/workspaces/<workspace>/README.md`
- 具体板 revision、板级基线、板级风险
  进入 `support_level/board_knowledge/<board>/README.md`

如果目标目录旁边已经有 `RELATION.yaml` 或 `<id>.RELATION.yaml`，
先读它作为机器索引，再进入 README / USAGE：

- 用 `owner` 确认当前阶段是否仍归 `compile`
- 用 `relations` 快速列出候选下沉对象
- 用 `case_required_for` 判断是否必须进入 `work/<case>/`
- 用 `warnings` 避免把 recipe、软件线、源码项目混成一层

但具体构建命令、版本核对和输入输出契约仍以 README / USAGE 为准。

文档分工要明确：

- 每一层目录下的 `README.md` 是描述文档
  负责说明这一层里有什么、怎么分布、下一步该往哪一层走
- 每个源码项目或具体工具旁边的 `USAGE.md` 是操作手册
  负责这个项目或工具自己怎么用、怎么编、怎么检查
- 每个编译对象目录下的 `README.md` 负责说明：
  它依赖什么
  正常从哪里开始编
  哪些目录不能直接拿来编

也就是说，目录层看 `README.md`，项目层看 `USAGE.md`。

### 共享基线 vs case 构建

- 共享基线原则上保持可还原
- 源码浏览、版本核对，以及可逆的 checkout / tag / branch 切换，可以直接在共享基线里做
- 只要要改、要编、要生成输出，就进 `../support_level/work/<case>/`
- `../support_level/work/<case>/` 是当前 case 的构建和临时产物目录，不应默认拿旧 case 产物继续复用

特别注意：

- 不要因为某个 workspace 里带着 `zephyr/` 或 `mcuxsdk/`
  就默认从那里开始编
- 对 `a55_rtos`，`heterogeneous-multicore` 是主对象；
  同工作区里的 `zsdk/`、`mcuxsdk/` 只是联动输入
- 对 `zephyr`，不要默认从 `hmc-workspace/zsdk/` 开始

也就是说：

- 主 Agent 负责确认本轮是否改动该编译对象，并把确认结果写到任务里
- 对象一旦确定，先由该对象 `README.md` 接手
- 真正落到源码项目时，再由对应项目 `USAGE.md` 接手

不要把“只是为了方便”而把单项目操作手册留在上层。

### 与其他层的边界

- 当前缺的是资源位置、固定输入、共享资产路径
  回 `support`
- 当前缺的是烧写、启动、登录、运行态验证
  回 `board-exec`
- 当前缺的是板 revision、板级默认形态、板级风险
  进对应 `board_knowledge`
