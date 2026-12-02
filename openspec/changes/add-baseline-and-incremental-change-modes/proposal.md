## Why

MASE 已具备新项目建模、Lite 流程、Brownfield 基线和历史变更影响链等能力，但它们分散在不同规则中。采用者容易把“新项目建立系统基线”和“已有项目上的新需求做增量变更”误解为同一套全量活动，造成重复文档、重复设计和不必要的 Token 消耗，或反过来遗漏对存量行为的保护。

本变更把两种工作模式显式化：新项目或首次 Capability 建立基线，已有系统的新需求、缺陷、重构和优化只描述并验证增量，同时保留风险升级和影响链的硬约束。

## What Changes

- 新增 `baseline` 与 `incremental` 两种 Change Mode，以及选择规则、可复用基线和升级条件。
- 规定 baseline 模式建立需求、设计、测试和门禁的首次事实；incremental 模式只维护行为差异、受影响范围、保护不变量、增量设计和回归范围。
- 为 Proposal、Spec 和设计模板增加模式、基线引用、复用事实和增量范围字段，避免重复复制既有设计。
- 更新 Agent 2、Agent 3、框架文档和 V2.5 培训讲义，明确需求评审可同时评审 Journey/Scenario 测试设计，并区分新项目与已有项目新需求的活动深度。
- 为 mode 路由与模板完整性增加 CLI/Schema 校验和回归测试；保持 Profile、Change Risk、影响等级与现有硬门禁语义不变。

## Capabilities

### New Capabilities

- `baseline-and-incremental-change-modes`: 定义建立系统基线与增量变更的选择、产物、复用和升级规则。

### Modified Capabilities

- `adaptive-process-profiles`: Profile 与 Change Risk 的产物选择增加 Change Mode 维度，但不改变风险下限。
- `lite-change-workflow`: Lite change 明确为 incremental 的最小路径，并在风险或范围扩大时无损提升。
- `impact-chain-analysis`: incremental 历史行为变更明确以影响链、保护不变量和回归范围作为前置约束。
- `current-mase-training-deck`: 培训讲义必须说明 baseline 与 incremental 的区别、需求/测试共同评审和风险适配深度。

## Impact

- 规则与文档：`project-rules.md`、`docs/MASE-framework.md`、`docs/user-guide.md`、`docs/glossary.md`。
- 模板与 Agent：Proposal、Capability Spec、详细设计、Agent 2/3 Skill。
- 运行时与校验：Change state/schema、CLI 初始化或检查逻辑及其 Python 测试。
- 培训：V2.5 讲义 YAML、生成 PPT 和讲义校验。
- 不修改任何采用 MASE 的产品项目，也不改变已发布 Profile、Change Risk、影响等级或 Release Overlay 的含义。
