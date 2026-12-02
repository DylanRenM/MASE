---
change: "<change-name>"
created: "YYYY-MM-DD"
agent: "agent-2-requirements"
---

## Why
<为什么做这个变更？解决什么问题？>

## What Changes
<变更的具体内容，按功能模块描述>

## Requirement Layer Impact

- 变更层次: <目标 / 流程 / 功能 / 场景>
- 是否影响业务流程: <是 / 否；是则说明受影响的 Journey>

## Change Mode and Baseline

- Change mode: <baseline / incremental>
- Baseline references: <baseline：首次建立的 Journey/架构/契约/测试/门禁；incremental：复用的既有事实链接或 ID>
- Incremental scope: <baseline：首批建立范围；incremental：受影响 Journey/Requirement/Scenario、保护不变量、允许变化和回归范围>

> Mode 表达本次工作是建立基线还是修改存量；不改变 Profile、Change Risk、影响等级或已触发硬门禁。增量变更引用既有事实，不复制未受影响设计。

## Capabilities

### New Capabilities
- `<capability-name>`: <一句话描述>

### Modified Capabilities
- `<capability-name>`: <修改内容>

## Impact
- 技术依赖: <需要什么基础设施>
- 存储: <存储需求>
- 性能: <性能影响>
- 外部依赖: <外部 API/服务>

## Out of Scope
- <明确不做的事>

## Observable Behavior Boundary

- Accepted behavior: <引用 Requirement/Scenario ID>
- Explicitly unchanged behavior: <历史行为或兼容边界>
- Prohibited/unconfirmed behavior: <宁可不擅自实现；确认、排除或删除前不得宣称完成>

## Stakeholders
- <干系人列表>

## Success Criteria
- [ ] <成功标准1>
- [ ] <成功标准2>

## Acceptance References

<!-- 不在 Proposal 重复测试全文；引用 specs 中稳定 Requirement/Scenario ID。 -->

- `<REQ-ID>`: <为什么它是成功标准；P0/P1/P2>

## Risk and Profile

- Base profile: lite（lightweight 轻量治理）/ standard（standard 标准治理）/ strict（heavyweight 重量级治理）
- Risk triggers: <不可信输入/并发/鉴权/迁移等；无则填 none>
- Capability escalation: <需要局部升级的 capability；无则填 none>
> Profile 按治理重量递进（lightweight→standard→heavyweight），产物逐层增加；Change Risk L1-L4 表达本次修改的治理重量，与 Profile 正交但共同决定 GatePlan。

## Quality Boundary

- Correctness: <如何正向覆盖需求，并把实际可观察行为反向归属到 Spec>
- Reliability exposures: <输入域 / 依赖域 / 内部状态域；不适用项及理由>
- Maintainability intent: <易读性、职责、变化隔离与长期维护目标>
- Delivery cost: <要避免的等待、重复测试、无效上下文或返工>
