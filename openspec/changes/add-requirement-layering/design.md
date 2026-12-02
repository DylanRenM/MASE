## Context

需求文档当前只有「功能层（Requirement）→ 场景层（Scenario）」两层，功能之间的端到端关系（时序、数据流、分支）隐式丢失。本文档把需求分层模型显式化，并落地到 spec / proposal 模板与 Agent 行为。

## Goals / Non-Goals

**Goals**

- 需求四层：目标 → 流程 → 功能 → 场景，以功能为核心，向上流程、向下场景。
- spec 显式表达「流程层」：功能间关系（时序、数据流、分支）+ 目标锚点。
- 测试分层由需求层级推导，不新增 `.mase/tests.yaml` 字段。
- 需求新增/变更时定位层次并判断流程影响。

**Non-Goals**

- 不为「目标层」单独建 spec 结构，复用 proposal 的 `Success Criteria` + `observable_behavior`。
- 不引入 spec 解析代码或 schema 校验（spec 仍是 markdown 约定）。
- 不改变 GatePlan / `.mase/tests.yaml` 运行时。

## Decisions

### D1 层级关系以功能为核心

- 功能（`Requirement`）= 核心层，单个能力。
- 向上：功能之间的关系聚合为流程（`Journey`），引用多个 `Requirement` ID。
- 向下：功能的细化拆分为场景（`Scenario`），归属在 `Requirement` 之下。
- 目标层复用 proposal `Success Criteria`，通过 Journey 的 `acceptance` 字段回指。

### D2 Journey 四字段

`Journey` 位于 `## ADDED Requirements` 之后、首个 `### Requirement` 之前（自顶向下阅读），四字段：

| 字段 | 语义 | 对应文章五要素 |
|---|---|---|
| `path` | 组成功能的有序列表，引用 `REQ-ID` | 时序、映射 |
| `data flow` | 功能间数据产出/消费 | 数据流 |
| `branch` | 条件路由到不同功能/场景 | 分支 |
| `acceptance` | 引用 proposal `Success Criteria` / 关键业务闭环 | 目标锚点 |

### D3 测试分两层 + 阶段归属

测试用例只分两层，功能测试（contract）不单列、并入场景测试：

| 需求层 | 测试用例 | 生命周期 |
|---|---|---|
| 流程 `### Journey` | 流程测试用例（端到端 GWT 验收描述） | 需求阶段完成 + 产品经理确认 |
| 功能 `### Requirement` | （无独立测试层，契约并入场景测试） | — |
| 场景 `#### Scenario` | 场景测试用例 | 需求阶段设计（GWT）+ 设计阶段实现（测试代码） |

推导是约定，不在 `.mase/tests.yaml` 增加 `demand_layer` 字段。

### D4 需求变更层次定位

需求新增或变更时，Agent 2 必须先定位变更落在哪个层次，再判断是否影响业务流程：

- 目标层变更 → 影响验收，通常传导到流程层。
- 流程层变更 → 直接改 Journey（path / data flow / branch）。
- 功能层变更 → 判断该功能是否参与某条 Journey；是则更新 Journey，否则只改 Requirement。
- 场景层变更 → 通常只改 Scenario，不传导流程。

落点：proposal 新增 `Requirement Layer Impact` 字段记录「变更层次 + 是否影响流程」。

### D5 测试用例生命周期阶段归属

- 需求阶段（Agent 2）：完成流程测试用例（Journey 端到端 GWT 验收描述）并交产品经理确认；完成场景测试用例设计（Scenario GWT）。
- 设计阶段（Agent 3）：完成场景测试用例实现（自动化测试代码 pytest/E2E）。
- 流程测试用例的自动化全链路实现不阻塞需求阶段确认，留到开发阶段落地。

## Risks / Trade-offs

- Journey 若被滥用为「必须穷举所有流程」会加重需求阶段负担。约束：仅在存在端到端关系时写 Journey；单功能、无流程关系的能力不强制。
- 四字段若过度展开会把 spec 变重。约束：字段是「引用 + 一句话」，不重复 Scenario 全文。
- 改 `project-rules.md` R02（位于 MASE:CORE 区块）需重算 source_hash 并重新生成 IDE adapters。
