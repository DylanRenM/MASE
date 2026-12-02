## Why

`frontend-skill` and `frontend-design` overlap on production Web UI guidance.
Loading both wastes context and can produce conflicting art-direction defaults.

## What Changes

- Replace both entries with the single discoverable Skill `frontend-degisn`
  (spelling retained exactly as requested).
- Combine prototype, production Web, native routing, accessibility, responsive
  design, visual direction, and verification handoff guidance.
- Remove the two legacy Skill directories and their distribution entries.

## Impact

- Changes the distributed Skill-name contract and requires consumers to use the
  new name.
- Does not alter Web E2E testing, requirements acceptance, or hard gates.
