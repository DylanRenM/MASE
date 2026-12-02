## ADDED Requirements

### Requirement: 实际差异复扫包含可观察行为归属
影响链复扫 SHALL 从实际 diff 提取新增或改变的可观察行为，并 SHALL 与质量契约中的 accepted requirement、质量不变量或必要工程约束归属进行对照。新增外部调用、持久化、消息、文件写入、缓存、权限、监控或资源行为如果未获归属 MUST 作为 unplanned behavior 阻止 matched。

#### Scenario: 实现顺手增加埋点
- **WHEN** 实际 diff 增加一个需求和质量契约均未声明的埋点调用
- **THEN** 复扫将该调用同时报告为新增调用边、副作用和无主行为，并阻止影响结论 matched

### Requirement: 行为归属与副作用预算共享扫描事实
MASE SHALL 复用实际 diff、调用边和副作用观测生成行为归属候选，MUST NOT 为影响链和正确性反向映射无差别重复扫描同一候选。实现 Agent 的归属建议只能作为评审输入，不能批准自己的 incidental 或 non-Spec 行为。

#### Scenario: 一次扫描发现新增消息发送
- **WHEN** 调用边和运行轨迹发现一个新增消息发送
- **THEN** 同一事实同时进入影响链 effect budget 与质量契约 observable behavior，且只由独立 scope disposition 决定是否接受
