## ADDED Requirements

### Requirement: Migration has a dry-run before mutation
MASE SHALL provide a spec-layout migration command with a dry-run mode that inventories source paths, destination paths, conflicts, affected state/evidence references and the backup plan without moving or deleting files.

#### Scenario: Preview a historical migration
- **WHEN** a user runs `mase spec migrate --dry-run` for a project using `openspec/`
- **THEN** the command lists the planned `spec/` destinations
- **AND** reports conflicts, affected evidence inputs and backup location
- **AND** leaves the source project unchanged

### Requirement: Migration is backed up and non-destructive
An actual migration SHALL create a recoverable backup before moving files, SHALL stop on unknown or conflicting content, and SHALL never silently delete the historical source layout.

#### Scenario: Migration encounters a destination conflict
- **WHEN** a destination path already contains different content
- **THEN** migration reports conflict and stops before changing that path
- **AND** the original source remains intact
- **AND** the backup and conflict report identify the exact paths

### Requirement: Migration preserves state and refreshes affected evidence
After a successful move, MASE SHALL update canonical path references from `openspec/` to `spec/`, verify the migrated state, and mark evidence whose input paths changed as stale until re-executed. It MUST NOT claim a migrated gate remains fresh solely because the result was previously passed.

#### Scenario: Migrate an active change
- **WHEN** `openspec/changes/demo/` is migrated to `spec/changes/demo/`
- **THEN** `mase-state.yaml`, gate inputs and generated views reference the new path
- **AND** path digests and affected evidence are re-evaluated
- **AND** changed-input gates require fresh execution before they are reported as passed

### Requirement: Migration is verifiable and recoverable
Migration SHALL report source and destination inventories, backup identity, checksums, post-migration checks and rollback instructions. A failed migration SHALL leave enough information to restore the pre-migration layout.

#### Scenario: Verify a completed migration
- **WHEN** migration completes without conflicts
- **THEN** `mase check` validates the new layout and state references
- **AND** the report includes the backup and inventory checksums
- **AND** the user can identify the recovery action without inspecting implementation logs
