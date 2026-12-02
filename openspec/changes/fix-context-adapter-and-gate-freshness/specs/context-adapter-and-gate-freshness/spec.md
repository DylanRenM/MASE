## ADDED Requirements

### Requirement: Generated adapters route task-scoped context first

MASE SHALL generate IDE adapters that instruct agents to run a change-scoped
context plan before loading detailed rules or Skill references.

#### Scenario: Agent begins a task in an adopted project

- **WHEN** an agent reads a generated adapter
- **THEN** it receives `mase context plan --change <change> --task <task> --json`
- **AND** it is directed to load returned references first and additional rules
  or Skills only when routed

### Requirement: Status uses the Gate Runner input contract

MASE SHALL assess automatic evidence freshness against the same complete input
set used to execute the gate, including declared inputs, dependency locks,
fixtures, config inputs, applicable impact artifacts, and selected test files.

#### Scenario: Dynamic gate evidence has not changed

- **WHEN** a gate ran with a dependency lock, test manifest, and selected test
  file and none of those inputs changed
- **THEN** status reports the evidence as fresh/passed

#### Scenario: A selected test changes after execution

- **WHEN** the selected test file changes after the gate ran
- **THEN** status reports the evidence as stale
