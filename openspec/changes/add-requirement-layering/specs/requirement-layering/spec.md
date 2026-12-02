# requirement-layering Specification

## Purpose

定义需求四层模型、流程（Journey）层结构、测试分层推导规则与需求变更层次定位，使需求从「目标 → 流程 → 功能 → 场景」层层递进，功能间关系显式化，测试分层由需求层级推导。

## Requirements

### Requirement: 需求四层模型

系统 SHALL 以功能为核心组织需求：目标层（业务价值，锚定 proposal `Success Criteria`）、流程层（功能间关系，`Journey`）、功能层（单个能力，`Requirement`）、场景层（功能细化，`Scenario`）。

#### Scenario: 功能向上聚合为流程

- **WHEN** 多个功能按端到端路径协作完成一个用户闭环
- **THEN** spec 中存在一个 `Journey`，其 `path` 按序引用这些功能的 `REQ-ID`

#### Scenario: 功能向下细化为场景

- **WHEN** 一个功能有多种行为需要澄清
- **THEN** 该 `Requirement` 之下包含多个 `Scenario`，每个描述一个可验证行为

### Requirement: Journey 层表达功能间关系

`Journey` SHALL 用四个字段表达功能间关系：`path`（时序）、`data flow`（数据流）、`branch`（分支）、`acceptance`（目标锚点），并 SHALL 引用组成功能的 `REQ-ID` 而非复制其内容。

#### Scenario: 流程声明时序与数据流

- **WHEN** 功能 A 产出订单号、功能 B 消费订单号
- **THEN** `Journey.path` 列为 `A → B`，`data flow` 声明 `A 产出 order_id → B 消费`

#### Scenario: 流程声明分支

- **WHEN** 流程在某步有成功/失败两条路径
- **THEN** `Journey.branch` 声明条件与各自走向的功能或场景

### Requirement: 测试分两层且按阶段产出

系统 SHALL 将测试用例分为两层：流程测试用例（验证 Journey 端到端业务闭环）与场景测试用例（验证 Scenario，含功能契约）；功能测试（contract）SHALL 合并进场景测试，不单列。系统 SHALL 按阶段产出：需求阶段完成流程测试用例（Journey 端到端 GWT 验收描述）并交产品经理确认、完成场景测试用例设计（Scenario GWT）；设计阶段完成场景测试用例实现（自动化测试代码）。且 SHALL NOT 在 `.mase/tests.yaml` 新增需求层次字段。

#### Scenario: 流程测试用例在需求阶段完成并确认

- **WHEN** 需求阶段产出 `Journey`
- **THEN** Agent 2 完成该 Journey 的端到端 GWT 验收描述（流程测试用例），并交产品经理确认

#### Scenario: 场景测试用例分两阶段产出

- **WHEN** 一个功能包含 `Scenario`
- **THEN** 需求阶段产出该 Scenario 的 GWT 设计，设计阶段实现为自动化测试代码

#### Scenario: 功能契约并入场景测试

- **WHEN** 一个功能的契约需要验证
- **THEN** 该契约由该功能 Scenario 的 GWT 断言覆盖，不设独立的 contract 测试层

### Requirement: 需求变更层次定位与流程影响判断

需求新增或变更时，需求 Agent SHALL 先定位变更落在哪个层次，再判断是否影响业务流程，并把结论记录到 proposal 的 `Requirement Layer Impact`。

#### Scenario: 功能层变更影响流程

- **WHEN** 一个功能的行为变更且该功能参与某条 `Journey`
- **THEN** Agent 更新该 `Journey` 的 `path`/`data flow`/`branch`，并在 proposal 标注「流程层受影响」

#### Scenario: 场景层变更不影响流程

- **WHEN** 变更只细化某个 `Scenario` 而不改变功能间关系
- **THEN** Agent 只改该 `Scenario`，proposal 标注「场景层变更，不影响业务流程」

### Requirement: 不强制穷举流程

系统 SHALL 仅在存在端到端关系时要求 `Journey`；单功能、无流程协作的能力 MUST NOT 被强制编写 `Journey`。

#### Scenario: 单功能能力无 Journey

- **WHEN** 一个能力不与其他功能组成端到端路径
- **THEN** spec 只含 `Requirement` 与 `Scenario`，不要求 `Journey`
