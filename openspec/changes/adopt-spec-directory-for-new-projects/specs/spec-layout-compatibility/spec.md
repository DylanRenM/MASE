## ADDED Requirements

### Requirement: New projects use the MASE spec layout
MASE SHALL initialize a new project with `spec/changes/` and `spec/capabilities/` as the canonical change and capability specification roots, and SHALL NOT create `openspec/` for a project with no existing specification layout.

#### Scenario: Initialize a new project
- **WHEN** `mase init` runs in an empty project root
- **THEN** the project contains `spec/changes/` and `spec/capabilities/`
- **AND** the generated templates and state references use `spec/` paths
- **AND** no `openspec/` directory is created

### Requirement: Historical projects remain readable
MASE SHALL detect an existing `openspec/changes/` layout and SHALL continue to read and write that layout for the project unless the user explicitly starts migration.

#### Scenario: Run status in a historical project
- **WHEN** a project contains active changes under `openspec/changes/` and no active `spec/changes/`
- **THEN** `mase status` loads those changes successfully
- **AND** all state, gate and context paths resolve under `openspec/`
- **AND** the report identifies the project layout as historical `openspec`

### Requirement: Layout resolution is centralized and deterministic
MASE SHALL use one layout resolver for CLI commands, state loading, gate inputs, context plans, impact analysis, quality checks, metrics and updates. The resolver MUST prefer an active `spec/` layout, fall back to an active historical `openspec/` layout, choose `spec/` when neither exists, and report conflict when both roots contain active changes.

#### Scenario: Both roots contain active changes
- **WHEN** `spec/changes/` and `openspec/changes/` both contain active changes
- **THEN** the resolver reports a layout conflict
- **AND** commands that could write or aggregate state stop without choosing one root silently

### Requirement: New public guidance uses MASE terminology
New-project templates, current documentation, Skills and training source SHALL describe the canonical layout as the MASE spec or change layout. Historical archive content MAY retain OpenSpec wording when it is part of the recorded provenance.

#### Scenario: Generate current project guidance
- **WHEN** MASE generates rules, templates or training content for the current version
- **THEN** its canonical examples use `spec/changes/` and `spec/capabilities/`
- **AND** it does not describe OpenSpec as a required external brand for new projects
