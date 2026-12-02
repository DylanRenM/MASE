# verification-milestones Specification

## Purpose
定义验证里程碑的派生规则，区分 development 时点必做的需求确认与 merge 时点可选的手测确认。

## Requirements
### Requirement: 验证里程碑由新鲜证据派生
MASE SHALL 独立派生 `working`、`dev_verified`、可选 `user_confirmed`、`merge_verified`、`candidate_frozen`、`release_ready`、`live_verified` 和 `observed`，并 MUST NOT 接受原始状态标签替代门禁证据。

#### Scenario: 聚焦测试完成后可手测
- **WHEN** development 时点的所有适用 gate 均为 fresh passed，但 merge/release gate 尚未执行
- **THEN** 状态报告 `dev_verified`，并明确允许本地手测但尚不可合并或发布

#### Scenario: 候选输入变化
- **WHEN** 已冻结候选的任一绑定输入发生变化
- **THEN** `candidate_frozen` 失效，后续 release_ready 也不得成立

### Requirement: 需求确认必做，手测确认可选
MASE SHALL 区分两种人工确认：影响用户行为的变更在 development 时点之前 MUST 满足需求确认门禁 requirement_confirmation（fresh 后方可派生 dev_verified）；手测确认 user_confirmation 仍是可选的 merge 时点门禁，未声明时 change 可从 dev_verified 进入 merge_verified。

#### Scenario: 影响用户行为的变更必须先确认需求
- **WHEN** 变更触发 requirement_confirmation 且该门禁未 fresh
- **THEN** 系统不派生 dev_verified，并指出需先人工确认需求

#### Scenario: 自动化变更不需要手测
- **WHEN** change 未选择手测确认 gate 且 merge gate 全部通过
- **THEN** 系统报告 `merge_verified`，不会因缺少形式化手测证据阻塞
