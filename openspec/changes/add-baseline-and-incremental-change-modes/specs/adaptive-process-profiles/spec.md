## ADDED Requirements

### Requirement: 工作模式与风险治理正交
MASE SHALL 将 Change Mode 与 Profile、Change Risk 和影响等级分别建模：Mode 决定建立基线还是复用并修改基线，Profile 决定基础过程风险，Change Risk 决定本次治理重量，影响等级决定历史波及验证深度。GatePlan SHALL 取风险和硬触发的适用并集，MUST NOT 因 baseline 或 incremental mode 降低门禁。

#### Scenario: 低风险增量需求
- **WHEN** Standard 项目以 incremental mode 修改一个局部展示行为且未命中硬风险
- **THEN** 它只维护受影响的需求、设计和测试差异，并按实际风险选择聚焦门禁

#### Scenario: baseline 命中高风险
- **WHEN** 新项目的 baseline change 包含鉴权或不可逆迁移
- **THEN** 系统仍按 Strict/L4 下限要求相应设计、评审、恢复和验证
