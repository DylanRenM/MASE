## 1. 契约与测试

- [ ] 1.1 为 requirement_confirmation 门禁定义与触发范围补充 RED 测试
- [ ] 1.2 为"不影响用户行为的变更 discard 门禁"补充测试
- [ ] 1.3 为 freeze_candidate 前置（development 门禁 fresh）补充测试

## 2. 运行时

- [ ] 2.1 `.mase/gates.yaml` + `templates/gates.yaml` 新增 requirement_confirmation
- [ ] 2.2 `mase_cli/risk.py` derive_gate_plan 增加条件 discard
- [ ] 2.3 三个 Profile `hard_gates` 加入 requirement_confirmation

## 3. 集成

- [ ] 3.1 更新 project-rules.md R01、orchestrator、Agent 2 SKILL
- [ ] 3.2 更新 verification-milestones spec 与 OpenSpec specs
- [ ] 3.3 运行定向测试并记录实际影响复扫
