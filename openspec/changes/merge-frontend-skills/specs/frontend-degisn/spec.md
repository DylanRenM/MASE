## ADDED Requirements

### Requirement: Single frontend Skill router

MASE SHALL distribute one discoverable frontend Skill named `frontend-degisn`.
It SHALL route reference prototypes, production Web UI, and native UI without
requiring an agent to load overlapping frontend Skills.

#### Scenario: Production Web UI request

- **WHEN** a task requests a Web component, page, app, or visual redesign
- **THEN** `frontend-degisn` supplies product-appropriate visual direction,
  accessibility, responsive behavior, and test-handoff guidance
- **AND** it does not require `frontend-skill` or `frontend-design`

#### Scenario: Requirements prototype

- **WHEN** a user-visible interaction needs prototype confirmation
- **THEN** `frontend-degisn` prioritizes flow/state coverage and confirmation
- **AND** the approved requirements Spec remains authoritative

### Requirement: Legacy frontend Skill removal

MASE SHALL remove `frontend-skill` and `frontend-design` from distributed
Skill directories and package data.

#### Scenario: Framework package is inspected

- **WHEN** the distribution manifest is enumerated
- **THEN** it includes `skills/frontend-degisn/SKILL.md`
- **AND** it includes neither legacy frontend Skill
