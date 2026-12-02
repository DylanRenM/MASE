## MODIFIED Requirements

### Requirement: 设计宗旨在框架表面一致
MASE 唯一规则源、README、现行框架/用户/设计/编码文档、Agent 指引、质量契约模板和当前培训课件 SHALL 对“让 Agentic Coding 高效开发并交付正确、可靠、优美的代码”保持语义一致，并 SHALL 一致解释需求边界、异常边界、易读性与长期可维护性及经过验证的交付成本。它们 MUST NOT 把单纯生成更多代码、减少测试、无差别防御、套用设计模式或跳过评审表述为框架目标。

#### Scenario: 同步核心规则后执行一致性检查
- **WHEN** 顶层设计宗旨或质量定义被修改
- **THEN** 自动验证确认核心文档、生成的 IDE adapter、Schema/模板和培训课件均包含一致的质量模型且不含旧五结果宗旨

### Requirement: Training source and deck match runtime vocabulary
The editable V2.5 training source and generated PPTX MUST include the correct/reliable/beautiful quality model and the full release progression including `target_ready`, explain the compact teaching progression relative to all schema phases, and match the current framework version.

#### Scenario: Training deck verification runs
- **WHEN** the V2.5 deck is rebuilt and verified from the editable YAML
- **THEN** required quality vocabulary, state vocabulary, version, editability, geometry, logo, and bounds checks all pass while protected V1/V2.4 digests remain unchanged

## ADDED Requirements

### Requirement: 质量契约运行时与分发内容一致
MASE SHALL 将质量契约 Schema、模板和 CLI 验证实现纳入 framework manifest、wheel runtime contract、初始化/更新指导和自动测试，且 SHALL 在采用项目缺少可选质量契约时给出风险路由提示而不是伪造通过证据。

#### Scenario: 分发 wheel 被验证
- **WHEN** 构建并检查 MASE 2.5 wheel
- **THEN** 质量契约 Schema、模板和 CLI 入口均存在且与仓库版本一致
