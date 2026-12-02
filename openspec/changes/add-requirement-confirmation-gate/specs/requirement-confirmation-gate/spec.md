# requirement-confirmation-gate Specification

## Purpose
定义需求确认门禁（requirement_confirmation）的声明、触发范围、必做语义与人工确认方式，使影响用户可见行为的变更在进入设计/开发前必须经人确认需求。

## Requirements
### Requirement: 需求确认门禁声明
系统 SHALL 支持 schema-validated 的 `requirement_confirmation` 门禁，声明为 stage: analysis、required_at: development、mode: manual，且 command 为 manual 占位。

#### Scenario: 门禁被规划为 development 时点人工确认
- **WHEN** 项目在 `.mase/gates.yaml` 声明 `requirement_confirmation` 且当前变更影响用户行为
- **THEN** `mase gate plan` 显示其为 manual 状态，下一步为 `mase gate manual requirement_confirmation`，而非自动执行

### Requirement: 触发范围限定为影响用户行为
系统 SHALL 仅对影响用户可见行为的变更选中 `requirement_confirmation`：声明 `observable_behavior_change` 触发器，或存在 UI 变化（has_ui 且 ui_change_kind 非 none）。纯内部重构、不改变对外行为的 Bug 修复 MUST NOT 被该门禁阻塞。

#### Scenario: 影响行为的变更被选中
- **WHEN** 变更声明 observable_behavior_change 触发器
- **THEN** GatePlan 包含 requirement_confirmation，required_at 为 development

#### Scenario: 纯内部重构豁免
- **WHEN** 变更既未声明 observable_behavior_change，也无 UI 变化
- **THEN** GatePlan 不包含 requirement_confirmation，可从 dev_verified 直接进入 merge_verified

### Requirement: 需求确认是 development 时点必做门禁
当 requirement_confirmation 被选中时，系统 SHALL 在 development 时点之前要求其 fresh；未 fresh 时 SHALL defer 非 analysis 门禁，并 SHALL 阻止候选冻结。

#### Scenario: 未确认需求阻断设计/构建路由
- **WHEN** 影响用户行为的变更其 requirement_confirmation 未 fresh
- **THEN** 非 analysis 门禁被 defer，候选冻结被阻止，计划指出需先人工确认需求
