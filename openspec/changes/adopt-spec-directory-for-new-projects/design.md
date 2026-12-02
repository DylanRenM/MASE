## Context

MASE 当前把变更规范、能力规范和归档快照放在 `openspec/` 下，CLI 和大量测试直接拼接该路径。新项目希望使用 MASE 自有的 `spec/` 名称，但历史采用项目和框架历史记录必须继续可读。该迁移横跨项目初始化、状态解析、门禁输入、上下文计划、影响分析、模板、Skills、文档和培训源。

约束：

- 新项目只能生成一个规范布局，避免 `spec/` 与 `openspec/` 同时成为活动事实源。
- 历史项目只要已有 `openspec/changes/` 或明确的旧布局事实，就继续使用旧布局，不要求用户立即迁移。
- 路径迁移会改变证据输入和状态引用，必须 dry-run、备份、摘要重算和失败恢复。
- 历史归档是事实记录，不能为了品牌清理而重写其路径或内容。

## Goals / Non-Goals

**Goals:**

- 新项目默认创建 `spec/changes/`、`spec/capabilities/` 和必要的规范元数据。
- 统一提供布局识别器和路径解析器，所有运行时模块通过它读取 change、capability、archive 和 state。
- 历史项目继续支持 `openspec/`，并在状态/诊断中提示可选迁移。
- 提供安全的 `mase spec migrate --dry-run` 与执行迁移流程，包含备份、冲突阻断、摘要重算和恢复提示。
- 更新新项目模板、Skills、文档、培训源和测试；用户可见术语采用“MASE 变更规范”。

**Non-Goals:**

- 不在本变更中删除历史 `openspec/` 目录或改写归档内容。
- 不把 `.mase/` 改名；门禁、测试清单和 evidence 仍属于 `.mase/`。
- 不修改业务产品代码，也不把 MASE 框架仓库与采用项目合并。
- 不把 `spec/` 设计成外部规范工具的兼容命令；兼容的是目录和 MASE 状态，不是第三方 CLI 的全部语义。

## Decisions

### 1. 新布局使用 `spec/changes`、`spec/capabilities`、`spec/archive`

避免生成 `spec/specs` 的重复语义。当前 `openspec/specs` 的能力规范迁移到 `spec/capabilities`；`openspec/master` 和归档视图在新布局使用 `spec/archive`。活动变更仍以 `spec/changes/<name>/` 为唯一事实源。

### 2. 通过布局解析器选择 canonical root

新增集中式 resolver，按以下规则返回布局：

1. 已存在 `spec/changes/` 或新布局元数据时，选择 `spec`；
2. 否则已存在 `openspec/changes/` 或旧状态时，选择 `openspec`；
3. 两者都不存在时，选择 `spec`，供新项目初始化；
4. 两者同时存在且都包含活动 change 时报告 conflict，不自动猜测或合并。

所有 CLI、GatePlan、context、impact、quality、metrics 和 update 代码只依赖 resolver，不再直接拼接根路径。

### 3. 历史兼容优先于自动迁移

历史项目默认只读兼容 `openspec/`。迁移必须由用户明确调用，先生成清单和冲突报告，再在备份成功后移动。迁移完成后重新计算所有涉及路径的 evidence 输入摘要、state 引用和 manifest 匹配；失败时保留备份并不删除源文件。

### 4. 新项目模板和公开文本使用 MASE 术语

新项目生成的 README、规则、Skills 和培训内容使用“MASE 变更规范”“spec/变更目录”等名称。历史变更、归档和 evidence 中的 OpenSpec 原文不做批量替换，以保持审计可追溯性。

### 5. 版本与兼容窗口

本变更在当前小版本引入新项目默认布局和旧布局兼容读取；移除旧布局运行时支持必须另行作为主版本变更。兼容窗口期间，`mase check/status` 显示布局名称、来源和迁移建议。

## Risks / Trade-offs

- [Risk] 新旧目录同时存在导致状态分裂 → resolver 将活动双布局判为 conflict，禁止继续写入。
- [Risk] 迁移后 evidence 输入摘要失效 → 迁移前记录清单和备份，迁移后只将受影响 gate 标为 stale 并要求重跑。
- [Risk] 外部脚本硬编码 `openspec/` → 新项目生成兼容环境变量/路径报告，并在诊断中列出硬编码路径；不静默创建第二套目录。
- [Risk] 培训和 Skill 仍残留外部品牌 → 对现行源文件做扫描校验；历史归档路径作为允许的审计例外。
- [Risk] `spec/` 与已有产品目录同名 → 初始化前检查目标路径，发现非 MASE 目录时阻断并要求用户选择。

## Migration Plan

1. 先实现只读 resolver 和新项目初始化，验证旧项目全部测试不变。
2. 更新模板、文档、Skills、培训和路径输入生成逻辑；新项目使用 `spec/`。
3. 增加 `mase spec migrate --dry-run`，输出源、目标、冲突、备份位置和需要重跑的 evidence。
4. 执行迁移时建立备份、移动明确清单、更新状态/manifest 引用并运行 `mase check`、相关测试和边界审计。
5. 观察一个兼容窗口；期间旧布局只读兼容，确认采用项目完成迁移后再规划主版本移除。

## Open Questions

- 新布局的能力规范目录最终是否命名为 `capabilities/`，还是需要保留更短的 `requirements/` 别名？实现阶段默认使用 `capabilities/`，如无额外约束不再引入第二别名。
- 是否需要在 `mase spec migrate` 中提供仅更新路径引用、不移动目录的修复模式？初版只提供 dry-run 和完整迁移，避免产生半迁移状态。
