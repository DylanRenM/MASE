## 1. 变更边界与失败证据

- [x] 1.1 建立本 change 的 mase-state、影响链和质量契约计划，锁定 MASE 运行时、文档与培训资产边界
  - reads: proposal.md, design.md, specs/correct-reliable-beautiful-quality-model/spec.md, templates/mase-state.yaml, templates/impact-analysis.yaml
- [x] 1.2 先增加质量契约 Schema/CLI、影响复扫、版本一致性和培训思想融合的失败测试
  - reads: tests/test_mase_impact_analysis.py, tests/test_mase_cli_operations.py, tests/test_mase_training_deck.py, tests/test_mase_profiles.py

## 2. 质量模型运行时

- [x] 2.1 实现 mase-quality-contract/v1 Schema、完整模板以及 `mase quality validate/status` 命令
  - reads: schemas/mase-impact-analysis.schema.json, templates/impact-analysis.yaml, mase_cli/impact.py, mase_cli/main.py
- [x] 2.2 为 bugfix-lite change.md 增加同构紧凑字段，并在 promote 时无损生成完整质量契约
  - reads: mase_cli/fix.py, templates, tests/test_mase_cli_operations.py
- [x] 2.3 将可观察行为归属复用到影响链实际 diff 复扫，并使无主/未计划行为阻止 matched
  - reads: mase_cli/impact.py, schemas/mase-impact-analysis.schema.json, tests/test_mase_impact_analysis.py
- [x] 2.4 将质量验证接入默认 GatePlan、初始化/更新和分发 manifest，避免重复测试和额外 L1/L2 人工暂停
  - reads: .mase/gates.yaml, templates/gates.yaml, mase_cli/commands/init_project.py, mase_cli/commands/update_project.py, framework-manifest.yaml

## 3. 规则、文档与版本一致性

- [x] 3.1 更新唯一规则源和框架/用户/设计/编码/术语文档，统一正确、可靠、优美与高效的定义
  - reads: project-rules.md, docs/MASE-framework.md, docs/user-guide.md, docs/design-principles.md, docs/coding-standards.md, docs/glossary.md
- [x] 3.2 更新 Proposal、Spec、契约、详细设计和评审模板，将正反向正确性、三类异常和维护性检查放入对应阶段
  - reads: templates/proposal.md, templates/specs/_capability_/spec.md, templates/contract.md, templates/detailed-design.md
- [x] 3.3 升级框架到 2.5.0，重新生成 IDE adapters，并验证 canonical hash、CLI、Node 和 wheel runtime 版本一致
  - reads: framework-manifest.yaml, pyproject.toml, package.json, mase_cli/__init__.py, scripts

## 4. 66 页 V2.5 培训融合

- [x] 4.1 从受保护 V2.4 建立版本化 V2.5 结构源和课件输出，扩展构建/验证脚本以保护 V1/V2.4 摘要
  - reads: training/mase-framework/mase-training-v2.4.yaml, scripts/build_mase_training_deck.py, scripts/verify_mase_training_deck.py
- [x] 4.2 在宗旨、需求、风险、设计、测试、评审和总结页融合双向正确性、三类异常/四种策略、易读性与长期可维护性中文图解
  - reads: training/mase-framework/mase-training-v2.5.yaml, openspec/changes/encode-correct-reliable-beautiful-quality-model/specs/current-mase-training-deck/spec.md
- [x] 4.3 生成并自动检查 66 页可编辑 V2.5 PPTX，完成几何、文本密度、图解关系、章节连续性和受保护资产复核
  - reads: scripts/build_mase_training_deck.py, scripts/verify_mase_training_deck.py, training/mase-framework/mase-training-v2.5.yaml

## 5. 验证与交付

- [x] 5.1 运行质量契约、影响链、CLI、文档、培训和分发聚焦测试并修复根因
  - reads: tests, current diff
- [x] 5.2 按实际 diff 复扫影响范围和可观察行为，确认没有 Pilot、网页缓存、截图或非 MASE 内容进入仓库
  - reads: impact-analysis.yaml, quality-contract.yaml, current diff
- [x] 5.3 运行 Python/Node 全量回归、OpenSpec strict、仓库边界和课件验证，形成候选结果
  - reads: .mase/gates.yaml, scripts/run_framework_regression.py, current diff
- [ ] 5.4 完成独立综合评审后归档 change，并按纵向工作包提交 MASE 2.5.0 候选
  - reads: mase-state.yaml, tasks.md, current diff
