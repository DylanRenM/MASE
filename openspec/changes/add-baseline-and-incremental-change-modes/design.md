## Context

MASE 当前已经通过 Profile、Change Risk、影响链、Lite change 和 Brownfield baseline 实现了大部分风险适配，但没有一个可机器读取的概念说明 change 是首次建立系统/Capability 基线，还是在已存在的基线上做增量变更。需求和设计 Agent 因而缺少统一的复用边界，培训材料也容易被理解为“所有新需求都要重新做新项目的完整活动”。

本设计仅治理 change 的工作模式，不改变 Profile、Change Risk、影响等级、Release Overlay 或现有硬门禁。

## Goals / Non-Goals

**Goals:**

- 在 `mase-state.yaml`、Proposal 和设计模板中显式记录 `baseline` 或 `incremental`。
- 让 baseline 建立首次需求、设计、测试和门禁事实，让 incremental 仅记录差异、基线引用、保护不变量和受影响验证范围。
- 保持所有模式都遵守风险升级、需求确认、影响链和双向追踪；仅减少无关重复，而非降低质量。
- 让 Agent、文档、CLI 校验和培训讲义使用同一术语和同一决策表。

**Non-Goals:**

- 不增加第四种 Profile，不重定义 Change Risk L1-L4 或影响等级 L1-L3。
- 不自动推断业务语义或将历史债务通过 `baseline` 模式豁免。
- 不修改采用 MASE 的产品仓库，也不迁移已有 change 的模式字段。
- 不要求 Lite change 从单文件流程提升为完整 OpenSpec。

## Decisions

### 1. 使用独立的 Change Mode 字段

`mase-state.yaml` 增加必填 `change_mode: baseline | incremental`；模板默认 `incremental`，因为绝大多数 change 修改已有系统。新项目的首个 change 或首次建立独立 Capability 基线显式选择 `baseline`。

选择独立字段而不是扩展 Profile 的原因是：Profile 表达产品/Capability 的基础风险，Mode 表达当前工作与既有事实的关系。二者正交，组合后再由 Change Risk 和影响等级决定实际门禁。

### 2. 通过引用复用基线，而不是复制文档

Proposal 新增 `Change Mode and Baseline`，设计模板新增 `Baseline Reuse and Design Delta`。baseline 模式列出首次建立的 Journey、Requirement、架构、契约、测试和门禁事实；incremental 模式必须列出复用的基线引用、受影响 Journey/Requirement/Scenario、保护不变量、Non-goals 与设计差异。

引用而不复制能使既有事实维持单一来源，也使 Agent 上下文保持在当前 change 的最小范围。

### 3. 需求与测试意图共同评审

两种模式均在需求阶段评审 Journey 流程 GWT 与 Scenario GWT；这是验收意图，不是自动化测试代码。设计阶段只将已评审 Scenario 实现为自动化测试，并将契约并入场景测试。baseline 评审首批业务闭环，incremental 只评审新增或受影响闭环。

### 4. 增量模式保持存量保护硬约束

当 incremental 修改历史运行时代码、契约、配置、Schema、消息或持久化行为时，影响链分析、保护不变量、受保护测试和实际 diff 复扫仍是前置/后置约束。`baseline` 不是绕过历史分析的标记；首次建立无需比较基线时必须显式记录不适用原因。

### 5. 用校验防止模式和产物相互矛盾

Schema 校验枚举值。项目检查在完整 change 的 Proposal/State 存在时检查二者 mode 一致；如果 incremental 缺少基线引用、受影响范围或保护不变量说明，则报告诊断。检查只验证结构和一致性，不试图自动判断业务模式。

## Risks / Trade-offs

- [把普通需求误标为 baseline] → 规则要求 baseline 仅用于新项目首个 change 或首次 Capability 基线；历史行为修改仍触发影响链。
- [字段增加文档负担] → Lite 单文件保持原状；完整 change 只增加紧凑引用和差异字段，不复制架构或测试全文。
- [自动检查误报] → 仅在完整 change 同时存在 State 与 Proposal 时检查，旧 change 缺字段保持兼容并给出迁移提示。
- [培训与运行时语义漂移] → 讲义源、生成 PPT 和验证脚本增加必需主题校验。

## Migration Plan

1. 发布新模板、Schema、文档、Agent 与培训源。
2. 新建完整 change 使用 `change_mode`；既有完整 change 可在下次实质更新时补充，不强制批量迁移。
3. Lite `change.md` 保持无 mode 字段；它按定义为 incremental 最小路径，promote 时生成 `change_mode: incremental`。
4. 回滚时移除新增字段和校验；既有 State Schema 对未知字段开放，不存在数据迁移或产品运行时风险。

## Open Questions

- 无。模式由提出变更的人选择，CLI 负责校验一致性而不擅自推断。
