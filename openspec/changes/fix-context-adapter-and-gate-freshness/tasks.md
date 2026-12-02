## 1. Contract and regression evidence

- [x] 1.1 Add failing adapter and full gate-input freshness regressions
  - reads: mase_cli/rules.py, mase_cli/gates.py, mase_cli/state.py, tests/test_mase_gate_planning.py

## 2. Implementation

- [x] 2.1 Route generated adapters through change-scoped context plans
  - reads: mase_cli/rules.py, project-rules.md, tests
- [x] 2.2 Reuse Gate Runner input derivation for status freshness
  - reads: mase_cli/gates.py, mase_cli/state.py, tests/test_mase_gate_planning.py

## 3. Verification

- [x] 3.1 Run focused context, gate, adapter, and distribution tests
  - reads: tests/test_mase_context.py, tests/test_mase_gate_planning.py, tests/test_distribution_integrity.py
- [ ] 3.2 Reconcile impact and record remaining independent manual approvals
  - reads: impact-analysis.yaml, current diff
