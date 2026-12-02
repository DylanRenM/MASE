## MODIFIED Requirements

### Requirement: Current framework narrative
The training deck SHALL identify itself as MASE v2.5 and SHALL teach the current risk-adaptive framework from canonical runtime sources. It SHALL cover the correct/reliable/beautiful quality model, bidirectional correctness, anti-interference design, readability and long-term maintainability, Profile and Change Risk separation, verification milestones, Lite promotion, Spec-derived contracts, boundary-tiered TDD, Gate DAG/cache evidence, candidate freeze, cost planning, context routing, Brownfield/Sandbox governance, and risk-driven property testing.

#### Scenario: Learner receives the current framework overview
- **WHEN** the V2.5 deck is opened from its cover through the summary
- **THEN** the learner sees the complete path from quality purpose, requirement and risk triage through implementation, evidence, completion, and archive without relying on v1.x or superseded v2.4 claims

### Requirement: Non-destructive and reproducible deliverable
The system SHALL preserve V1 and released V2.4 files and SHALL generate an editable 16:9 `MASE框架培训讲义V2.5.pptx` from a versioned structured source and deterministic build script.

#### Scenario: Deck is rebuilt
- **WHEN** the V2.5 build runs twice with unchanged source and environment
- **THEN** both outputs have the same slide structure and extracted text, and the existing V1 and V2.4 files remain byte-identical

### Requirement: 课件前置呈现设计宗旨
MASE 2.5 可编辑课件 SHALL 在六项原则和六步开发主线之前明确说明“高效开发并交付正确、可靠、优美的代码”的顶层宗旨，并 SHALL 解释正确性管理需求边界、可靠性管理异常边界、优美性管理易读性与长期可维护性、高效性管理经过验证的交付成本；课程总结 SHALL 回收同一模型。

#### Scenario: 学员开始学习 MASE
- **WHEN** 学员从开场进入框架全景和原则章节
- **THEN** 学员先理解三项代码质量和一种交付方式，再学习 Agent、流程和门禁

## ADDED Requirements

### Requirement: 三篇思想融入现有 66 页主线
V2.5 课件 SHALL 保持八章 66 页，并 SHALL 将“正向需求覆盖 + 反向行为归属”放入需求/正确性章节，将输入/依赖/状态三类异常与感知/恢复/隔离/优雅退化放入风险、设计和测试章节，将结构、坏味道、可读性及长期可维护性放入设计/评审章节。相关内容 MUST NOT 集中追加为文章附录。

#### Scenario: 学员沿六步开发主线学习
- **WHEN** 学员从需求确认推进到设计、构建、验证和评审
- **THEN** 正确、可靠、优美的机制在首次需要的位置出现，并与既有影响链、契约、TDD 和 GatePlan 连接

### Requirement: 文章思想使用可编辑中文图解
V2.5 课件 SHALL 使用 PPT 原生可编辑形状表达双向正确性闭环、三类异常与四种策略、易读性与长期可维护性关系，且 MUST NOT 依赖网页截图、页面缓存或外部网络才能讲授。

#### Scenario: 离线打开课件
- **WHEN** 学员在无网络环境打开 V2.5 PPTX
- **THEN** 所有思想图解、文字和关系仍完整可见且可编辑
