# Verification Summary

## Historical layout dry-run

Command:

```bash
python3 -m mase_cli.main spec migrate --dir . --dry-run --json
```

Result: passed with `ok=true`; the current MASE checkout was identified as the historical `openspec` layout. The report listed `openspec/changes -> spec/changes` and `openspec/specs -> spec/capabilities`, reported no conflicts, made no file changes, and provided the recovery statement that dry-run mode is non-mutating.
The report also includes the UTC backup plan and source/destination inventory digests; no evidence sidecars were affected in this checkout.

## Focused validation

- Layout, migration, CLI, context, state, gate, impact, quality, governance and release tests: 278 passed (excluding the repository-boundary residue audit).
- Review remediation regressions: canonical Lite promotion/context discovery, migration directory creation and merge, malformed-state preflight rejection, evidence-sidecar reporting and stale evidence marking.
- Training deck tests: 13 passed.
- Training deck verifier: 66 slides, 683 editable text shapes, 0 geometry issues.
- Strict change validation: passed.
- Distribution integrity test: passed in the focused suite.

## Known repository condition

The repository boundary audit still reports pre-existing generated/user residue (`.venv`, `build`, `mase.egg-info`, `node_modules`, `uv.lock`). This change does not delete or overwrite those files.
