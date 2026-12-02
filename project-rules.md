<!-- MASE:CORE:START source_hash=bacf7526844937533c7570a66b8d31bcf82c9155be6e23fb2c28dcd8ce23a8bd -->
# MASE v2 核心工程规则

> 唯一人工维护规则源。IDE 适配文件由工具生成；详细规范按任务读取，禁止全量预加载。

## 设计宗旨（IDE 适配器抽取）

MASE 的设计宗旨是：**让 Agentic Coding 高效开发并交付正确、可靠、优美的代码**。

所有过程、Agent、Skill 和门禁取舍都必须回到四个可验证维度：**正确性管理需求边界，可靠性管理异常边界，优美性管理软件的易读性与长期可维护性，高效性管理经过验证的交付成本**。高效不等于跳过验证；优美不等于套用设计模式或追逐统一指标，消除坏味道时必须用影响链和受保护测试守住历史行为。

高效性的三条执行细则（LLM 每次会话必须遵循）：
- **不做重复动作**：本规则定义的活动与 IDE 内置的框架（如 Trae/Claude Code/Cursor 自带 skills、微循环、自动测试触发等）重复时，优先选择证据更充分、复用现有受保护测试或已有产物的一方；两边各执行一次同一件事视为等价重复违规，除非一方的结果明确被另一方引用而非重跑。
- **不做无用功**：影响链范围明确未被触达的代码、验证条件未发生变化的门禁（输入/diff/受保护测试基线三方都未变）、候选状态仍新鲜未改动的全量回归，直接复用新鲜证据或跳过对应动作，不重新执行。
- **节约 Token（建议）**：上下文输入按本规则的 context plan 路由和最小化原则加载；LLM 输出优先采用结构化清单（bullets/tables）而不是长篇叙述，不重复上下文中已给出的事实，单次输出不超出当前决策所需信息量。

正确性必须双向证明：从已接受需求正向追踪到实现与测试，并将实际新增或改变的可观察行为反向归属到已接受的 Spec。未归属行为必须确认、排除或移除；未确认范围遵循"宁可缺、不可擅自多做"，但在确认或排除前不能宣称完成。

可靠性必须覆盖三类异常域：输入域、依赖域、内部状态域。针对命中风险组合感知、恢复、隔离与优雅退化策略；四种策略不是所有变更都必须机械执行的四层门禁。

优美性采用"信号—判断—处置"：重复、复杂、过深嵌套、命名含混、职责混杂、隐式耦合等指标只产生项目内预警，由上下文判断是否形成维护性阻断，再以聚焦重构、测试保护或明确接受完成处置。不得把函数行数、嵌套层数或重复率设为跨语言统一硬阈值，也不得为满足形式而强制设计模式。

## 硬下限摘要（IDE 适配器抽取）

以下硬下限在每次 IDE 适配器加载时锚定，任何情况下不得跳过或弱化为形式：

- Confirm user-visible behavior before claiming completion; do not invent unconfirmed scope. (→R01)
- Test before implementation: write failing tests (Red → Green → Refactor) unless a scoped, recorded POC exception is granted. (→R06)
- Analyze impact before changing historical behavior; protect baseline tests; reconcile actual call paths, call edges and side effects. (→R04)
- Map accepted behavior forward to implementation/tests; map actual observable behavior back to accepted Specs; remove unowned deltas. (→R02,R04)
- Assess input-domain, dependency-domain and internal-state-domain failures; apply sense/recover/isolate/graceful-degrade per risk profile. (→R05)
- Keep API contracts 100% and UI P0 E2E 100%; do not report build or process liveness as release evidence. (→R11)
- Diagnose root cause before fixing bugs; patch-only suppression is rejected; scan for the same risk class after fix. (→R07,R08)
- Back up before destructive migration, deletion, rollback or overwrite; dry-run first and report conflicts on unknown schemas. (→R10)
- For releases, bind immutable artifact identity, verify real consumer paths, and retain tested recovery plus an observation window. (→R12)
- Keep product code, data, backups, demos and generated caches outside the MASE framework repository. (→R14)
- Distinguish baseline vs incremental change mode; reuse unaffected facts but preserve impact analysis and protected regressions. (→R13)
- Load detailed docs and Skill references only when the current Profile, risk or task routes them via `mase context plan`. (→context-plan)

## 过程 Profile

Profile 按「治理重量」从低到高分三档，语义维度是 **lightweight（轻量治理）→ standard（标准治理）→ heavyweight（重量级治理）**。机器枚举值保持 `lite`/`standard`/`strict`，以下分别标注语义别名以便准确理解：

- `lite`（语义别名：**lightweight 轻量治理**，失败成本低，流程最精简）：低风险本地工具、MVP、小范围变更。
- `standard`（语义别名：**standard 标准治理**，有真实用户使用，该做的都做到）：UI、文件解析、外部依赖、并发或持久化项目。
- `strict`（语义别名：**heavyweight 重量级治理**，涉及高风险领域，万无一失才放心）：鉴权、支付、医疗、金融、监管或不可逆迁移。
- Capability 遇到不可信输入、归档解析、并发、鉴权、密钥或迁移时只能升级门禁，不能降级。

> 三个档位是「递进包含」关系：standard 的要求 = lite 的要求 + 额外治理；strict 的要求 = standard 的要求 + 更高层治理。Profile 之间是治理重量的差异，不是代码风格严格程度或功能数量的差异。

Profile 的机器定义见 `profiles/*.yaml`，标准风险触发器见 `profiles/risks.yaml`；change 的唯一状态源是 `mase-state.yaml`。主 `stack` 只允许 generic/python/swift，其他技术写入 `toolchains`。

Profile 只表达产品或 Capability 的基础风险；每次修改另以 Change Risk L1–L4 表达本次治理重量。Change Risk 与历史代码影响链的 L1–L3 是两个独立等级，状态和报告必须写出全名。认证、授权、密钥、额度、迁移或不可逆写入至少为 Change Risk L4；公共 API、核心算法、跨模块业务语义、并发或持久状态机至少为 L3，硬下限不可由人工声明降级。

## 不可违反的规则

### R01 需求确认

影响用户行为（`observable_behavior_change` 或存在 UI 变化）时，`requirement_confirmation` 是 development 时点的必做手动门禁（含 Lite），未 fresh 不得路由设计/构建或冻结候选；有 UI 时先原型确认后开发。纯重构、修 Bug 和无 UI 变更不触发该门禁，也不强制制作原型。

### R02 需求结构与测试映射

需求按目标、流程、功能、场景四层组织，以功能为核心向上聚合为流程、向下细化为场景；需求新增或变更须定位所在层次并判断是否影响业务流程。测试用例分两层：流程测试用例（需求阶段完成 Journey 端到端 GWT 验收描述并交产品经理确认）与场景测试用例（需求阶段设计 Scenario GWT、设计阶段实现为自动化测试代码；功能契约并入场景测试）。需求评审同时评审相关 Journey/Scenario 测试设计，而不是只审需求文字。

### R03 风险先行

仅对外部依赖、未知工具链和高风险边界做技术预研与可重跑 POC。当前 change 之前项目中已建立的结构化证据（已有 Spec、已归档证据、已跑通的受保护测试、已完成的 impact-analysis.yaml）可直接引用其 execution ID / Spec ID / Test ID，不重新执行相同调研。新引入的技术、依赖或工具链仍需做可重跑 POC。

### R04 影响链先行

修改历史运行时代码、公共契约、配置、Schema、消息或持久化行为时，设计/实现前必须完成影响链分析，实现后必须按实际 diff 重新计算影响范围并与批准的影响链对比（即复扫）。纯注释/格式需无行为变化的分类证据才可豁免；程序消费的日志不豁免。

签名、语义、异常、副作用、幂等、并发、持久化、超时和重试均不变时才可只追踪直接调用方；契约或语义变化必须沿调用链追踪到影响传出的最外层调用方（系统边界），并检查非直接调用的隐性影响通道（序列化格式、AOP/反射拦截、配置/SPI 绑定、消息消费方、定时任务、异步回调）。沿调用链递归追踪 3 层仍未到达系统边界时停止递归并触发人工处置，不能宣称分析完整。

影响等级根据影响链分析结果确定，不由 Profile 决定（Lite 项目触及系统边界仍按 L3，Strict 项目内部实现不变也可 L1）：L1（语义和副作用不变、低频有证据、无未验证隐性通道）= 调用方单元测试 + 新旧差异契约；L2（核心路径或调用频率未知）= L1 + 适用集成 + AI 差异说明 + 人工评审；L3（公共契约或业务语义变化波及系统边界）= L2 + 架构评审 + 全链路冒烟 + 灰度停止条件 + 回滚验证。当调用方 >10、系统边界 ≥3、三层未收敛或隐性依赖不可控时触发人工介入阈值（非失败），AI 不得继续，必须由人工选择版本隔离、特性开关、拆分或终止。`impact-analysis.yaml` 是影响事实源，三份说明由它生成并随基线/diff/规则/Spec/契约/测试/范围变化而过期。

功能测试证明新行为做到了什么，不能证明旧行为未被削弱。实现前锁定批准的文件/符号、受保护不变量和禁止范围；实现后按 diff 复扫，越界文件/符号/调用边即失效，无法比较时声明未验证。受保护测试（修改前已存在）与新增测试必须区分；删除/跳过/弱化受保护测试需理由和人工审批。L2/L3 声明副作用预算并用运行证据核对；AI 的附带/非 Spec 变更自述只供评审，不能自我批准。

### R05 契约边界

API/公共协议的输入、输出和行为语义必须有契约测试。模块和函数契约由业务不变量或高风险触发，不做无差别三层契约。

复杂输入空间、解析/序列化、数值边界、状态机、不可信输入、并发不变量或兼容性变更命中时，评估属性测试或模型测试。属性测试补充但不替代确定性样例与回归测试；不得凭属性测试结果推断 Spec 未声明的语义（如幂等、往返一致性、默认值）。失败必须保留可重放的最小反例（Property ID、工具/版本、seed、收缩反例）并固化为回归测试。

### R06 分级 TDD

先写失败测试再实现。development 时点运行相关 unit/contract 并形成 `dev_verified`，即可启动本地服务交付手测；merge 时点运行适用契约、集成、构建和评审并形成 `merge_verified`。功能、测试与可选人工确认稳定后冻结最终候选，再在 release 时点对该候选运行一次全量测试与适用 E2E。失败修复或候选输入变化才重跑最终认证，不在构建阶段提前刷全量门禁。

### R07 根因分析

Bug 修改前必须形成可验证的根因假设，并先取得失败证据。

### R08 系统化修复

修复根因、补测试并扫描同类风险；不接受只遮蔽症状的临时补丁。

### R09 可回滚提交

按纵向工作包或 Capability 完成提交 Conventional Commit；不再按对话次数提交。

### R10 非破坏迁移

删除、回退、覆盖用户文件或框架迁移前必须先 dry-run 并备份。生成文件被修改、Schema 未知或内容无法验证时报告冲突并保留原文件，不静默覆盖。Brownfield 失败只有具备稳定签名、负责人、期限和处置 change 的非硬门禁记录才能进入基线。

### R11 硬门禁

以下硬门禁不得删除、跳过或普通基线化；详细定义见对应 spec：

- API 契约 100% 通过；UI P0 E2E 100% 通过且 sandbox 恢复一致（`executable-gate-evidence`）。
- UI 修改必须分类为 presentation/interaction/journey，只有 journey 或影响关键闭环的 interaction 才强制 P0 E2E；旧 `ui_changed: true` 在细分前保守按 journey（`risk-scoped-e2e-automation`）。
- 自动门禁的 passed 只能由门禁执行器产生；人工证据只能满足声明 `mode: manual` 的 gate（`executable-gate-evidence`）。
- 门禁依赖以 `requires` 形成无环 DAG，覆盖以 `covers` 声明，复用以完整缓存键判定，候选约束以 `candidate_bound` 声明（`gate-dag-and-subsumption`）。
- 浏览器测试三层分级：P0 必须穿透真实 UI/路由/受控持久化；重试后通过标记 flaky；影响映射不确定时扩大 P0 范围，不得返回空集合（`risk-scoped-e2e-automation`）。
- L1/L2 不要求形式化人工证据；L3 一次独立综合审查；L4 按风险分项独立判断。实现 Agent 自查只标记自查，不能满足独立人工门禁（`risk-scoped-review-routing`）。

### R12 发布完整性

计划打包、发布、部署、线上验证或恢复时启用可选发布覆盖层（`Release Overlay`），但不新增 Profile。候选、制品、目标、线上与观察证据分别产生 `candidate_ready`、`artifact_ready`、`target_ready`、`live_verified`、`observed`，不得把制品就绪或进程/HTTP 存活报告为发布成功。发布必须绑定不可变制品身份与来源，停服/切流/发布前完成可前置预检，按真实消费者路径验证，并在清理旧版本或备份前保留可验证恢复路径和观察窗口。清单不是通过证据；release gate 必须属于当前发布覆盖层/门禁计划，遵守意图、权限和阶段前序，且只有门禁执行器或声明为 `mode: manual` 的人工证据可满足。

### R13 变更治理

影响用户可见行为、公共契约、过程语义或分发内容的变更必须先创建 MASE 变更规范 change，并以提案、规格、设计和任务形成可验证闭环后实施。新项目把 change 放在 `spec/changes/`；历史项目的 `openspec/changes/` 继续兼容读取。纯内部修复仍须保留失败证据、测试和根因，但无需为不改变需求契约的机械整理虚构新能力。

完整 change 必须声明 `change_mode`：`baseline` 只用于新项目首个 change 或首次建立独立 Capability 基线，建立首批需求、设计、测试和门禁事实；`incremental` 用于已有系统的新需求、修复、重构、优化和安全加固，只记录行为差异、基线引用、受影响范围、保护不变量和回归范围。Mode 不改变 Profile、Change Risk、影响等级或已触发硬门禁；incremental 触及历史行为仍必须执行影响链，baseline 只有不存在比较基线时才可记录不适用原因。

### R14 框架仓库边界

MASE 根目录只允许过程框架运行时、唯一规则源、现行文档、MASE 培训源/受保护课件、测试和治理元数据。采用 MASE 的产品、产品数据、通用培训、研究演示、历史备份和生成缓存必须位于独立同级目录，不得以"默认排除"代替物理分离。提交前运行 `python3 scripts/audit_repository_boundary.py`；未知顶层目录、嵌套产品/仓库或生成残留必须阻断。

## 上下文路由指令（IDE 适配器抽取）

Before changing or reviewing this project, run `mase context plan --change <change> --task <task> --json` (or `mase context plan --change <change> --capability <name> --json`) and read the returned references first. `project-rules.md` and Skill references are NOT preloaded for every session; load them only when the plan explicitly routes them, as they are the single maintained rule source.

## Token 上下文规则

每个工作包默认只读取：当前 Spec、相关接口、相关测试、当前 diff、最近交接摘要。历史设计、培训、其他产品、归档和未命中的 Skill reference 默认排除。真实 Token 与字符数代理指标必须明确区分。

读取前优先运行 `mase context plan --change CHANGE --task TASK --json` 或 `mase context plan --change CHANGE --capability NAME --json`；先读取返回的引用，再按计划路由加载规则和 Skill。宽泛 change 目录只报告范围诊断，不自动递归加载。二进制、隐藏缓存和默认排除文件不得进入文本上下文；超过 Profile 预算时必须收窄范围，只有显式覆盖并记录原因才能继续。被排除文件只有在明确覆盖时才能进入计划并记录原因。

输出 Token 节约（建议）：默认用清单/表格等结构化形式输出，不重复输入上下文中已陈述的事实；在结果足以支持下一步决策时停止展开，不写背景介绍、通用道理或与该时点无关的未来规划长文；除非该任务的 Spec 明确要求长文档输出，否则单轮回复不要包含超过决策所需的描述性段落。

门禁计划从等价历史证据计算 development/merge/release/observe 的 p50/p90；样本不足必须显示 unknown。默认预算为 Change Risk L1 development 5 分钟、L2 development 15 分钟、L3 merge 30 分钟；超限只允许延迟尚未到时点的 release 门禁、收窄 selector、消除同候选等价重复或复核风险分级，禁止自动跳过硬门禁。效率指标至少区分缓存命中、同候选等价冗余、失败定位、代码完成到可手测、候选冻结到发布认证；缺失事件不得补造为 0。

可手测等待收益按 `1 - T_new(dev_verified) / T_old(pre-hand-test)` 计算，并必须与候选到发布认证耗时、返工率和逸出缺陷分开报告。延迟到 release 的全量门禁仍计入发布成本，不得冒充被消除。少于 3 个等价样本时百分位必须为 `unknown`；观测中位数只能作为低置信度方向性估算。

`mase-state.yaml` 只携带当前事实和紧凑证据索引；完整结构化记录与日志位于 `.mase/evidence/<change>/`，仅在调试指定 execution 时按需读取。门禁执行器默认只返回状态、耗时、有限失败摘要和完整日志路径；只有人工调试明确使用 `--verbose` 时才流式回显完整输出。

## 按需规范索引

| 场景 | 读取 |
|---|---|
| 流程与 Profile | `docs/MASE-framework.md`、`profiles/*.yaml` |
| 编码 | `docs/coding-standards.md` |
| 设计评审 | `docs/design-principles.md` |
| 初始化/结构 | `docs/project-structure-spec.md` |
| UI E2E | `skills/webapp-testing/SKILL.md` 及命中的平台 reference |
| Bug | `skills/bug-fixer/SKILL.md` 及命中的问题路径 |
| 打包、发布、部署、线上验证、故障恢复 | `skills/release-software/SKILL.md` 及发布覆盖层命中的 adapter reference |

`framework-manifest.yaml` 定义发布资源、生成目标和默认上下文排除目录。
<!-- MASE:CORE:END -->

<!-- MASE:PROJECT-EXTENSIONS:START -->
<!-- 在此维护采用项目自己的附加规则；mase update 会原样保留本区块。 -->
<!-- MASE:PROJECT-EXTENSIONS:END -->
