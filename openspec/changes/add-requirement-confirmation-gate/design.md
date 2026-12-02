## Context

MASE 2.5 已有 manual gate 机制（impact_review / architecture_review / code_review / independent_review 均为 mode: manual），也有 `required_at: development` 的 analysis 门禁（impact_analysis、quality_contract）。但需求确认没有硬门禁：R01 的"影响用户行为时先确认可验收需求"是软规则，Agent 2 的 Handoff 没有强约束，三个 Profile 的 hard_gates 都不含需求确认。

## Goals / Non-Goals

**Goals:**

- 让"影响用户行为的变更在进入设计/开发前必须经人确认需求"成为硬门禁。
- 复用现有 manual gate + required_at 机制，不引入新时点、不新增里程碑枚举。
- 纯内部重构、不改变对外行为的 Bug 修复不被迫做需求确认。

**Non-Goals:**

- 不把需求确认做成所有变更（含纯重构/Bug）的强制门禁。
- 不新增"需求确认"独立里程碑名；它作为 development 时点的必做门禁体现。
- 不改变手测确认（user_confirmation）的可选语义。

## Decisions

### 1. requirement_confirmation 复用 manual gate，required_at: development

新增 `requirement_confirmation`（stage: analysis、required_at: development、mode: manual、command: [manual]）。analysis 门禁未 fresh 时，plan_change 会 defer 所有非 analysis 门禁；freeze_candidate 要求 required_at <= merge 的门禁 fresh，因此该门禁在 dev_verified 之前必须 fresh。与手测确认 user_confirmation（merge 时点、可选）是两种不同的人工确认。

### 2. 触发范围 = 影响用户可见行为

复用现有元数据信号判断"影响用户行为"：
- `observable_behavior_change` ∈ risk.triggers（可观察行为变化）
- 或 `product.has_ui` 且 `impact.ui_change_kind != none`（UI 变化）

两者皆无则视为纯内部重构/不改变对外行为的 Bug 修复，在 derive_gate_plan 里 `gates.discard("requirement_confirmation")`。

### 3. 通过 hard_gates 声明"必做"，通过 discard 声明"豁免"

三个 Profile 的 hard_gates 统一加入 requirement_confirmation（默认选中、不可 baseline），再在 derive_gate_plan 里对不影响用户行为的变更 discard。这与 p0_e2e / ui_contract 的条件 discard 同款，避免新增触发字段。

## Risks / Trade-offs

- [误判"影响用户行为"] → 若变更改变对外行为但未声明 observable_behavior_change 或 UI 变化，会漏触发。缓解：R01 与 Agent 2 明确要求影响行为必须声明触发器；impact 复扫可兜底。
- [Lite 过度加重] → 用户明确要求 Lite 也必做；但 Lite 的确认只要求 spec 可测试，不强制原型（无 UI 时）。
- [manual 门禁进入 hard_gates 的语义] → 已有 independent_review 先例（strict），证明 manual gate 可入 hard_gates。

## Migration Plan

1. Schema 与 gates.yaml 先支持 requirement_confirmation 定义。
2. risk.py 增加条件 discard，profiles 加入 hard_gates。
3. 更新 R01、orchestrator、Agent 2 与 verification-milestones spec。
4. 回滚：移除 gate 定义与 hard_gates 条目即可，旧变更不受影响。

## Open Questions

- 无；"影响用户行为"的信号已复用现有元数据，不加新字段。
