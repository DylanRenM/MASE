## ADDED Requirements

### Requirement: 顶层质量模型统一交付取舍
MASE SHALL 以“让 Agentic Coding 高效开发并交付正确、可靠、优美的代码”为宗旨，并 SHALL 将正确性定义为需求边界、可靠性定义为异常边界、优美性定义为易读性与长期可维护性、高效性定义为经过验证的交付成本。

#### Scenario: 流程提速建议牺牲长期质量
- **WHEN** 一项建议能缩短当前生成时间但会增加无主行为、静默失败或未来修改成本
- **THEN** MASE 不将其认定为高效，并保留与实际风险相称的正确、可靠和优美性验证

### Requirement: 正确性同时验证正向覆盖和反向归属
MASE SHALL 验证每项已接受 Requirement/Scenario 有实现与测试归属，并 SHALL 将本次新增或改变的可观察行为反向映射到已接受需求、质量不变量或必要工程约束。未确认项 MUST 保持未完成；`unowned`、未接受的 incidental/non-Spec 行为或无法解释的额外副作用 MUST 阻止完成。

#### Scenario: AI 增加需求未声明的 API 字段
- **WHEN** 实际 diff 使响应新增一个调用方可观察字段，但该字段没有 accepted requirement、质量不变量或已批准工程约束
- **THEN** 反向映射将其标记为无主行为并阻止 change 完成

#### Scenario: 不确定需求范围
- **WHEN** Agent 无法确认某项行为是否属于需求
- **THEN** Agent 默认不实现并记录待确认项，且在确认、明确排除或补齐前不宣称需求完成

#### Scenario: 必要监控行为有质量归属
- **WHEN** 可靠性要求必须记录解析失败指标且该行为已由质量不变量接受
- **THEN** 监控行为可以映射到该质量不变量而不被误判为多余业务功能

### Requirement: 反向映射聚焦可观察变化
MASE SHALL 只强制枚举本次新增或改变且可由用户、调用方、状态、文件、持久化、消息、网络、权限、缓存、日志/监控或资源使用观察到的行为。纯局部实现步骤只有改变契约、结果或副作用时才进入行为清单。

#### Scenario: 内部变量重命名
- **WHEN** 一个局部变量重命名不改变返回值、异常、副作用、资源或可观察时序
- **THEN** MASE 不要求为该局部步骤创建独立行为归属

### Requirement: 可靠性按三类异常域评估
MASE SHALL 按输入域、依赖域和内部状态域识别适用 exposure，并 SHALL 为每项适用 exposure 定义失败表现、预期行为、测试和剩余风险。系统 MUST NOT 静默吞掉非空输入的空结果、无限等待依赖，或把部分/半成品结果报告为完整成功。

#### Scenario: 非空输入得到异常空结果
- **WHEN** 解析非空输入后得到空结果且契约没有声明空结果为正常成功
- **THEN** 系统产生明确失败或不完整状态及可操作的感知证据，而不是静默返回完整成功

#### Scenario: 外部依赖永久不返回
- **WHEN** 适用依赖超过声明的时间边界
- **THEN** 系统按契约停止等待并返回失败、恢复、隔离或降级结果中的已声明行为

#### Scenario: 半成品状态存在
- **WHEN** 工作在完成前中断并留下部分结果
- **THEN** 消费者能够区分部分与完整状态，且半成品不会被晋升为最终结果

### Requirement: 抗干扰策略按风险组合
MASE SHALL 将感知、恢复、隔离和优雅退化作为可组合策略，而不是所有 Capability 必须逐级通过的统一成熟度门禁。所选策略 MUST 与失败成本和 Change Risk 相称；不适用层必须有理由，新增 fallback 不得掩盖错误或发明未声明语义。

#### Scenario: 低风险纯函数只需明确失败
- **WHEN** 一个低风险纯函数无外部依赖、无持久状态且输入域有限
- **THEN** 明确校验和可观察失败可以满足适用可靠性要求，不强制增加熔断、缓存或降级

#### Scenario: 高风险依赖需要隔离和降级
- **WHEN** 核心路径依赖可能超时并造成队列堆积，且业务允许使用明确标记的最近稳定结果
- **THEN** 质量契约选择超时感知、资源隔离和带新鲜度标记的降级，并映射确定性故障测试

### Requirement: 优美性保障易读性和长期可维护性
MASE SHALL 检查结构与职责、命名与意图、重复与复杂度、变化隔离、测试可设计性及坏味道处置。工具阈值 MAY 产生预警，但核心框架 MUST NOT 用跨语言固定行数、嵌套深度或重复率单独裁决通过；每个命中信号必须有修复、接受理由或后续责任。

#### Scenario: 静态工具报告长函数
- **WHEN** 项目阈值将一个函数标记为过长
- **THEN** 评审结合职责、业务复杂度和变化成本决定拆分或接受，不因单一行数自动失败或自动通过

#### Scenario: 抽象只服务假想需求
- **WHEN** Agent 提议设计模式但无法指出当前 accepted requirement 或已知变化点
- **THEN** MASE 按 YAGNI 拒绝该抽象，不把模式数量当作优美性

#### Scenario: 重构历史结构
- **WHEN** 为消除坏味道需要修改历史代码
- **THEN** 重构仍受影响链、变更 envelope、受保护测试和实际 diff 复扫约束

### Requirement: 质量契约是分级事实源
MASE SHALL 为完整 change 提供 Schema 校验的 `mase-quality-contract/v1` 事实源和 `mase quality validate/status` 入口，并 SHALL 让 bugfix-lite 在单一 `change.md` 中使用同构紧凑字段。风险扩大时 SHALL 无损提升为独立质量契约，不要求 Lite 从开始就维护第二份源文件。

#### Scenario: Lite 修复没有新增可观察行为
- **WHEN** 一个 L1/L2 bugfix-lite 只恢复已接受行为且异常面和结构风险均未扩大
- **THEN** change.md 中的紧凑质量结论足够，不强制生成完整 YAML

#### Scenario: Lite 修复发现外部依赖异常风险
- **WHEN** 实现发现新的依赖 exposure、公共行为或大范围重构
- **THEN** workflow promote 并生成可由 CLI 校验的完整质量契约，同时保留原 change.md 来源

### Requirement: 完成结论绑定实际输入
质量结论 SHALL 绑定 accepted Spec、规则、风险、测试清单和实际 diff 摘要。任一绑定输入变化 MUST 使完成结论 stale；development 可保留 planned 项，merge/complete MUST 没有无主行为、未验证的必需 exposure 或未处置的阻断性坏味道。

#### Scenario: 验证后新增外部调用
- **WHEN** 已验证 diff 之后又新增一个外部调用
- **THEN** 正确性反向映射和可靠性 exposure 结论变为 stale，并在重新复扫前阻止完成

### Requirement: 质量证据复用既有门禁
MASE SHALL 让质量契约选择现有 unit、contract、property/model、fault-injection、integration、P0 和 final gate，而 MUST NOT 为每个质量维度重复执行等价测试。L1/L2 不新增形式化人工暂停；L3 的独立综合评审 SHALL 同时判断正确、可靠和优美性。

#### Scenario: 一个故障测试同时证明契约与可靠性
- **WHEN** 同一确定性测试既验证依赖超时契约又验证隔离后的状态不变量
- **THEN** GatePlan 复用该 Test ID 和 evidence，不为两个质量标签重复运行同一候选
