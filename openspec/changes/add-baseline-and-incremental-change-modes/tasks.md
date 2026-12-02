## 1. Mode Model and Templates

- [x] 1.1 Add `change_mode` to the state schema and state template; make the complete-change default incremental.
- [x] 1.2 Add baseline reference and incremental scope sections to Proposal, Capability Spec and detailed-design templates.
- [x] 1.3 Make Lite promotion generate `change_mode: incremental` without changing the single-file Lite path.

## 2. Runtime Validation and Tests

- [x] 2.1 Validate state/Proposal mode consistency and required incremental planning fields for complete changes.
- [x] 2.2 Add focused regression tests for baseline/incremental state, template fields, Lite promotion and diagnostics.

## 3. Process Guidance

- [x] 3.1 Update canonical rules, framework guide, user guide and glossary with the mode decision table and non-downgrade constraints.
- [x] 3.2 Update Agent 2 and Agent 3 routing for joint requirement/test review, baseline establishment and incremental design.

## 4. Training and Verification

- [x] 4.1 Integrate baseline/incremental distinction into existing V2.5 requirements and design slides and speaker notes.
- [x] 4.2 Extend training-deck verification and run focused framework, OpenSpec and PPT validation.
- [x] 4.3 Reorganize the V2.5 narrative around concrete decisions and actions, reduce duplicated abstractions, and verify the revised teaching flow.
