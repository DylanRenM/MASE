## ADDED Requirements

### Requirement: Lite 保持增量最小路径
MASE SHALL 将 `bugfix-lite` 视为 incremental mode 的单文件最小路径。Lite change SHALL 记录验收行为、Non-goals、影响范围、根因/RED、测试和回滚；它不要求维护完整 mode 产物。提升为完整流程时，生成的 state SHALL 默认 `change_mode: incremental`，并要求补齐复用基线与增量范围。

#### Scenario: Lite 修复提升为完整 change
- **WHEN** L1/L2 修复因公共契约或持久化风险提升为 standard
- **THEN** promote 保留原 `change.md`，生成 `change_mode: incremental` 的完整 state，并提示补充基线引用、保护不变量和受影响范围
