## ADDED Requirements

### Requirement: 工作模式不豁免影响链分析
MASE SHALL 把 Change Mode 作为影响分析上下文，而不是豁免开关。incremental mode 触及历史行为时 MUST 执行适用分析；baseline mode 只有在不存在比较基线时才可记录不适用，且一旦修改已存在运行时代码或公共契约，仍 MUST 执行影响链分析。

#### Scenario: baseline change 修改已生成的基础模块
- **WHEN** baseline change 在后续任务中修改已存在的基础模块或公共契约
- **THEN** MASE 不因该 change 标记为 baseline 而跳过调用方、隐性依赖和受保护测试分析
