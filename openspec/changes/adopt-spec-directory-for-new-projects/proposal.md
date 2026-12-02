## Why

MASE 当前对外暴露 `openspec/` 目录和 OpenSpec 术语，令新项目看起来依赖一个外部过程品牌，也让 MASE 自己的变更规范边界不够清晰。新项目应直接使用 MASE 的 `spec/` 目录和中文/MASE 术语，同时不能破坏已经采用 `openspec/` 布局的历史项目。

## What Changes

- **BREAKING for new-project defaults**: 新项目初始化默认创建 `spec/changes/` 与 `spec/capabilities/`，不再创建 `openspec/`。
- MASE CLI、门禁、上下文路由、状态检查、指标和影响分析优先读取 `spec/`，历史项目检测到 `openspec/` 时继续兼容读取。
- 为新旧布局建立明确的布局识别和路径解析策略，禁止同一项目同时存在两个活动布局而产生歧义。
- 提供 dry-run、备份和可恢复的历史项目迁移能力；迁移前后重新核对路径摘要、证据输入和状态引用。
- 更新模板、Skills、文档、培训讲义和测试，使新用户看到的是 MASE 变更规范，而不是 OpenSpec 品牌；历史归档中的原始事实不重写。
- 保留旧布局的只读/兼容读取窗口，并在状态和诊断中明确提示迁移建议。

## Capabilities

### New Capabilities

- `spec-layout-compatibility`: 识别 MASE 新旧变更目录布局，选择新项目默认 `spec/` 或历史项目兼容的 `openspec/`。
- `spec-layout-migration`: 对历史项目执行 dry-run、备份、迁移、校验和恢复。

### Modified Capabilities

无。新旧布局识别、状态路径解析和上下文排除规则的行为契约统一收录在上述新能力中，避免在多个旧规范中重复维护同一套兼容规则。

## Impact

影响 `mase_cli` 的初始化、更新、状态、门禁、上下文、影响分析、质量、指标和修复命令；影响模板、框架清单、仓库边界审计、Agents/Skills、文档、培训源与测试。新项目行为发生变化，历史项目需保持现有命令和路径可用；迁移会改变项目文件路径，因此必须提供备份、dry-run、输入摘要重算和失败恢复。
