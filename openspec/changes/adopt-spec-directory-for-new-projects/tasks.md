## 1. Layout Resolution

- [x] 1.1 Add a centralized layout model/resolver for canonical `spec/` and historical `openspec/` roots, including new, legacy, and dual-active conflict states.
- [x] 1.2 Add focused tests for layout detection, precedence, conflict reporting, and path generation for changes, capabilities, archives, and state.

## 2. New Project Defaults

- [x] 2.1 Update project initialization, update, templates, manifest and repository-boundary rules so new projects create `spec/changes/` and `spec/capabilities/` without creating `openspec/`.
- [x] 2.2 Update generated project metadata, default gate/test inputs and context exclusions to use the selected layout.
- [x] 2.3 Add CLI integration tests proving new projects use `spec/` and historical projects retain `openspec/` behavior.

## 3. Runtime Compatibility

- [x] 3.1 Route status, state, gate planning/running, context planning, impact analysis, quality, metrics, fix workflows and update checks through the layout resolver.
- [x] 3.2 Ensure historical state, evidence inputs and archived paths remain readable without rewriting their recorded provenance.
- [x] 3.3 Add conflict blocking when both layouts contain active changes, with actionable diagnostics and no silent writes.

## 4. Migration Command

- [x] 4.1 Implement `mase spec migrate --dry-run` inventory, destination mapping, conflict detection, affected evidence listing and backup plan output.
- [x] 4.2 Implement non-destructive migration with backup identity, explicit file moves, state/reference updates and unknown-content blocking.
- [x] 4.3 Recompute changed path digests, mark affected evidence stale, run post-migration checks and emit recovery instructions.
- [x] 4.4 Add migration tests for dry-run no-op, destination conflicts, backup creation, successful migration, stale evidence and recovery metadata.

## 5. Skills, Documentation and Training

- [x] 5.1 Update current project rules, user guide, framework docs, glossary, templates, Agents and Skills to describe MASE `spec/` terminology and historical compatibility.
- [x] 5.2 Update the training source and generated PPT so new-project examples use `spec/` and explain `openspec/` only as a historical layout.
- [x] 5.3 Scan current (non-archive) user-facing resources for unintended OpenSpec brand/path references while preserving historical change records.

## 6. Verification and Release

- [x] 6.1 Run focused resolver, CLI, migration, state/evidence, repository-boundary and context-routing tests.
- [x] 6.2 Run strict spec validation, training-deck build/verification and framework distribution checks.
- [x] 6.3 Perform a dry-run against a representative historical project fixture and record backup, conflict, rollback and post-migration evidence.

## 7. Review Remediation

- [x] 7.1 Keep Lite promotion artifacts in the change-local `specs/` directory so context, gates and quality checks discover them in both layouts.
- [x] 7.2 Make migration create canonical directories, reject malformed state before moving, merge directories without nesting, and run post-migration `mase check` when project metadata is available.
- [x] 7.3 Report the planned backup location, source/destination inventory digests, real evidence sidecars and explicit stale evidence updates.
- [x] 7.4 Add canonical Lite/context and migration regressions for path discovery, invalid state, evidence staleness and migration output.
