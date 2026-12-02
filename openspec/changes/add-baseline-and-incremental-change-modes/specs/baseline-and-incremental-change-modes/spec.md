## ADDED Requirements

### Requirement: 完整 change 显式声明工作模式
MASE SHALL 让每个完整 change 在 `mase-state.yaml` 和 Proposal 中声明 `baseline` 或 `incremental`。`baseline` 仅用于新项目的首个 change 或首次建立独立 Capability 基线；`incremental` 用于已有系统的新需求、缺陷、重构、优化和安全修复。Mode SHALL NOT 改变 Profile、Change Risk、影响等级或已触发硬门禁。

#### Scenario: 新项目建立首个能力基线
- **WHEN** 新项目创建首个支付 Capability 的完整 change
- **THEN** Proposal 与 state 都声明 `change_mode: baseline`，并记录首次建立的需求、设计、测试和门禁事实

#### Scenario: 已有系统增加新需求
- **WHEN** 已有系统为订单列表增加筛选行为
- **THEN** Proposal 与 state 都声明 `change_mode: incremental`，并只描述本次行为差异和受影响范围

### Requirement: 基线与增量产物分别记录首次事实和差异
baseline mode SHALL 记录首次建立的 Goal、Journey、Requirement、Scenario、架构/契约、测试和门禁事实。incremental mode SHALL 引用复用的既有事实，并记录受影响 Journey/Requirement/Scenario、Non-goals、保护不变量、允许变化和设计差异；它 MUST NOT 复制未受影响的既有设计或测试全文。

#### Scenario: 增量需求复用既有订单旅程
- **WHEN** 筛选功能参与已有订单查询 Journey
- **THEN** change 引用该 Journey，记录筛选新增的 Scenario、保持不变的权限和排序规则，以及受影响测试，而不复制整个订单架构

### Requirement: 需求评审共同评审测试意图
MASE SHALL 在需求评审中同时评审 Journey 流程测试用例和 Scenario 场景测试用例。Journey GWT SHALL 由产品或需求负责人确认业务闭环；Scenario GWT SHALL 定义可自动化的行为、边界和异常，自动化测试代码由设计阶段实现。baseline 评审首批关键闭环，incremental 仅评审新增或受影响的闭环。

#### Scenario: 增量需求进入设计
- **WHEN** 新增或修改的 Journey/Scenario 已通过需求确认
- **THEN** Agent 3 接收已评审的 GWT 测试设计并实现自动化测试，不重新解释需求验收语义

### Requirement: 增量模式保护存量行为
incremental mode 修改历史运行时代码、契约、配置、Schema、消息或持久化行为时 SHALL 执行适用影响链分析，锁定保护不变量和受保护测试，并在实现后按实际 diff 复扫。baseline mode 在不存在比较基线时 SHALL 记录影响分析不适用原因；它 MUST NOT 用 mode 绕过已存在历史行为的分析。

#### Scenario: 增量变更触及公共 API
- **WHEN** incremental change 修改已有公共 API 的输入或业务语义
- **THEN** 系统要求影响链、兼容性契约、受影响调用方验证和实际差异复扫
