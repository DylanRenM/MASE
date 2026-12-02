## Why

需求阶段目前缺少强制的人工确认门禁：Agent 2 产出 spec / 测试用例 / 原型后，可以直接进入设计开发。R01 的"人对需求确认后才能进入下一个阶段"只是软规则，Lite / Standard / Strict 三个 Profile 的 `hard_gates` 都不含需求确认。结果是 AI 可能基于未经人确认的需求继续设计实现，把"可测试的澄清 + 等价类覆盖"的产出当作已被接受，从而在错误的需求边界上投入。

## What Changes

- 新增 `requirement_confirmation` 手动门禁（stage: analysis、required_at: development、mode: manual），复用现有 manual gate 机制。
- 三个 Profile 的 `hard_gates` 都加入 `requirement_confirmation`，使需求确认成为不可跳过的硬门禁。
- 触发范围限定为"影响用户可见行为"的变更（声明 `observable_behavior_change` 触发器，或存在 UI 变化）；纯内部重构、不改变对外行为的 Bug 修复豁免。
- 在 `derive_gate_plan` 中加入条件化选择：不影响用户行为的变更 `discard` 该门禁，与 `p0_e2e` 的条件 discard 同款。
- R01 从软规则升级为硬门禁表述，明确"影响用户行为的变更，需求确认 fresh 前不得进入设计/开发"。
- orchestrator 与 Agent 2 的交接处明确触发需求确认，确认前不进入下一阶段。
- `verification-milestones` 区分"需求确认（development 时点必做）"与"手测确认（merge 时点可选）"。

## Capabilities

### New Capabilities

- `requirement-confirmation-gate`: 定义需求确认门禁的定义、触发范围、必做语义与人工确认方式。

### Modified Capabilities

- `stage-aware-gate-planning`: 增加"影响用户行为的变更才触发 requirement_confirmation"的规划逻辑。
- `verification-milestones`: 区分需求确认（development 时点必做）与手测确认（merge 时点可选）。

## Impact

- 影响 `.mase/gates.yaml`、`templates/gates.yaml`、三个 Profile、`mase_cli/risk.py`、`project-rules.md`、两个 Agent SKILL 与 verification-milestones spec。
- 不降低既有 Profile、Change Risk、API、P0、候选与发布硬门禁；纯内部重构/不改变对外行为的 Bug 修复因豁免不受影响。
