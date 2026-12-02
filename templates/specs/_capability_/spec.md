## ADDED Requirements

<!-- 需求四层：目标(proposal Success Criteria) → 流程(Journey) → 功能(Requirement) → 场景(Scenario)，以功能为核心 -->
<!-- 测试分两层：Journey→流程测试用例(端到端 GWT，需求阶段完成、产品经理确认)；Scenario→场景测试用例(需求阶段设计 GWT、设计阶段实现测试代码；功能契约并入场景测试) -->
<!-- baseline：建立首批 Journey/Requirement/Scenario；incremental：仅增加或修改受影响行为，并在 Proposal 引用既有基线、保护不变量和回归范围。 -->

### Journey: <JOURNEY-ID> <流程名>

> priority: P0/P1/P2 · risk: low/medium/high · tests: <流程测试标签>

<一句话端到端业务路径：把哪些功能串成什么用户闭环；单功能、无流程关系的能力可省略本节>

- **path**: <REQ-1 功能名> → <REQ-2 功能名> → <REQ-3 功能名>
- **data flow**: <REQ-1> 产出 `<X>` → <REQ-2> 消费 `<X>` 产出 `<Y>`
- **branch**: 当 `<条件>` 时 → <走向的功能/场景>；否则 → <另一路径>
- **acceptance**: <流程测试用例：端到端 GWT 验收描述，需求阶段完成并交产品经理确认；引用 proposal 的 Success Criteria>

### Requirement: <REQ-ID> <需求名>

> priority: P0/P1/P2 · risk: low/medium/high · tests: <测试标签>
> observable_behavior: <用户/调用方/状态/副作用可观察的结果>

系统 SHALL/MUST <可验证的行为要求>。

#### Scenario: <场景名>

- **WHEN** <触发条件>
- **THEN** <可观察结果>
- **AND** <必要的附加结果>

#### Failure Boundaries

- **INPUT DOMAIN** <非法、边界、组合或恶意输入的可观察结果；不适用则说明>
- **DEPENDENCY DOMAIN** <超时、失败、漂移或部分可用时的结果；不适用则说明>
- **INTERNAL STATE DOMAIN** <状态机、并发、事务、资源或持久化异常时的结果；不适用则说明>

#### Behavior Ownership

- Implementation/tests: <正向关联的代码与 Test ID>
- Reverse ownership: <本次实际新增/改变行为应回指本 Requirement/Scenario；无主行为阻断完成>
