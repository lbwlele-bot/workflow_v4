# 高级与兼容编译路径

任务指定 manifest/request 时使用本页。公开项目清单走 [compile](../SKILL.md) 中的常用流程。工具说明、请求和状态 schema 见 [USAGE.md](../../../../../support_level/tools/compile-tool/USAGE.md)。

## 旧 flashbin 深度模式

旧 flashbin 深度模式使用以下 case 文件：

- `records/compile-manifest.yaml`
- `records/compile-request.yaml`

manifest 必须按 `compile-tool/SOFTWARE_STATE_SCHEMA.md`
覆盖 dependency profile 中的全部候选组件；
未使用组件填写 `not_applicable + reason`。

流程固定为：

1. 执行 `compile-tool requirements <manifest>`，确认当前 component
   触发的受约束参数清单
2. 执行 `compile-tool assess <manifest>`
3. 如果是 `ACQUIRE_REQUIRED`，保留源码准备计划并核对任务授权，
   再以同一 hash 执行 `compile-tool acquire`
4. 重新 `assess`，读取 `MATCHED / CHANGES_OBSERVED` 状态摘要
5. 按任务明确的范围和意图，在 schema v2 request 的 `decision.scope/reason` 中
   声明直接变更组件和理由。`MATCHED` 是状态证据；有明确工程理由时，子 Agent 可在任务范围内安排重编
6. 请求按 `compile-tool/REQUEST_SCHEMA.md` 绑定 manifest 和 assessment；
   unit 只能位于 scope 或其显式下游
7. 执行 `compile-tool prepare <request>`
8. 子 Agent 保存并自行核对 `prepare` 输出的受约束参数、assessment、
   执行范围、工作目录、环境变量和原始命令
9. 符合任务授权时直接执行 `compile-tool run <request>`。超出范围或缺关键输入时回交证据

`state/software-state.yaml` 只能由工具生成。
不要手工填写 hash、把失败产物标成成功，或绕过 decision scope
增加无关平级组件。

managed Git 的 case source 只承载源码身份。普通 out-of-tree 构建的 cwd
必须位于源码树外；命中 `isolated_git` policy 的 in-tree component 必须使用
compile-tool 显示的 `build/.compile-tool/<target>/<component>/source/`。
不要通过 `.gitignore` 或 manifest 生成路径白名单隐藏构建生成物。

只要源码、配置、工具链、产物、依赖图或受约束参数发生变化，
旧 assessment hash 就失效；必须重新 assessment 和 prepare。

不要全局要求 SoC、silicon revision、封装、板型、DDR 和软件版本。
参数是否允许 assumption/default，或者必须询问用户，
以 compile target、源码项目或 workspace 旁边的 `COMPILE_POLICY.yaml`
为机器权威。

当前 OEI 和 imx-mkimage/flashbin 的 `silicon_revision`
是 `must_ask_user`：不知道就停下来问用户；
manifest 中必须记录 `source: user`，对应 make 命令必须显式包含同值
`REV=<value>`，不能依赖项目默认值。

SMFW rebuild 还必须声明 `smfw_config`，并按 policy 执行：
删除 `configs/<smfw_config>/` 生成目录、`make really-clean`、
`make config=<smfw_config> cfg`、`make config=<smfw_config> all`。
不能删除 `.cfg` 源文件或整个 `configs/`。

## 通用目标

Linux、Zephyr、A55 RTOS 和后续普通 target
使用通用 schema v2 状态单元，在当前 case 准备：

- `records/compile/<target>/manifest.yaml`
- `records/compile/<target>/request.yaml`

`target: linux` 是窄化的长构建例外：`run` 将编译 stdout/stderr
完整写入 case 的 `logs/compile/linux/`，以进程退出判定结束，
成功只返回耗时与日志路径，失败才返回受限摘要。
不要在外层反复读取该日志判断进度。这个例外不传播到
Zephyr、A55 RTOS、flashbin 或 M SDK。

调用流程仍是 `assess -> 必要时 acquire -> prepare -> run`。
manifest 只列本次实际需要的 component、明确来源、配置、工具、
watched inputs、产物和已知依赖。工具只传播 manifest 明确写出的
`depends_on`，不补猜未知依赖。imx-mkimage 是一个窄例外：工具只读取选定
ref 的 `soc.mak` target 依赖以得到 M payload 文件名，不执行 Make recipe；
普通 target 仍不解析 Makefile、Kbuild 或 west manifest。

普通通用状态单元只能使用 `rebuild`；公开清单生成的受控预编译单元可使用
`import`。文件级增量和 `west build` 是否使用
`-p always` 仍由项目手册和工程判断决定。普通组件使用 clean、mrproper、
really-clean 或递归强制删除时，必须在 request 中显式说明 destructive 理由。
新增普通 target 默认只增加 manifest，不为它新增 Python profile。

schema v1 只保留给尚未纳入软件状态维护的临时命令；
它只做请求形状和原始命令校验，不更新 `software-state.yaml`，
也不应用 component 参数规则。

在本工作区的规范流程中，
不直接执行裸 `make`、`cmake`、`ninja`、`bitbake`
或其它真实编译命令。
通用或兼容请求里的原始命令来自本轮任务、compile target 或项目 `USAGE.md`。compile-tool 展示、校验和执行请求里的命令。

SCFW 发布包和仍未迁移的 flashbin 场景继续走兼容入口。当前 i.MX94/i.MX95 已覆盖的项目清单组合通过 recipe contract、固定资产规则及 producer 状态检查输入。含 M payload 的 imx-mkimage 公开清单消费 M SDK producer 的 `nxp.mcore.bin`。
