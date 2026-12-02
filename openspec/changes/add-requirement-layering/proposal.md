## Why

需求目前只有「功能层（Requirement）→ 场景层（Scenario）」两层，缺少「流程层」的显式表达。功能之间的端到端关系（时序、数据流、分支）在文档里是隐式的，导致 AI 只能生成零散的单点场景用例，拼不出业务流程。同时，需求新增或变更时没有「定位变更层次 + 判断是否影响业务流程」的约束，局部改动容易遗漏对上游流程的连锁影响。

## What Changes

- 建立需求四层模型：目标 → 流程 → 功能 → 场景，**以功能为核心**，向上聚合为流程（功能间关系），向下细化为场景（功能拆分）。
- `spec` 模板新增 `Journey`（流程）层，用四字段显式表达功能间关系：`path`（时序）、`data flow`（数据流）、`branch`（分支）、`acceptance`（目标锚点）。
- 目标层复用 proposal 的 `Success Criteria` + `observable_behavior`，不单独建层。
- 测试用例分两层：流程测试用例（Journey 端到端 GWT 验收描述，需求阶段完成并交产品经理确认）与场景测试用例（需求阶段设计 Scenario GWT、设计阶段实现自动化测试代码；功能契约并入场景测试）；不在 `.mase/tests.yaml` 新增字段。
- `proposal` 模板新增需求层次影响字段，落点「本次变更发生在哪个层次 + 是否影响流程」。
- Agent 2 在需求阶段完成流程测试用例并交产品经理确认、完成场景测试用例设计；Agent 3 在设计阶段实现场景测试用例。

## Capabilities

### New Capabilities

- `requirement-layering`: 定义需求四层模型、Journey 层结构、测试分层推导与变更层次定位规则。

### Modified Capabilities

- `framework-content-boundaries`: spec 与 proposal 模板的内容结构随需求分层扩展。

## Impact

- 影响 `templates/specs/_capability_/spec.md`、`templates/proposal.md`、`agents/agent-2-requirements`、`agents/agent-3-development`、`project-rules.md` R02、`docs/MASE-framework.md` 与测试。
- 纯约定层变更：spec 是 markdown 约定，无解析代码，不改 `.mase/tests.yaml` 与 GatePlan 运行时。
- 不降低既有 Profile、Change Risk、API、P0、候选与发布硬门禁。
