## Why

MASE 2.5 already provides `mase context plan`, but generated IDE adapters still
instruct every agent to read the whole rule source before a task plan exists.
That defeats task-scoped context selection. Separately, status inspection
recomputes automatic gate evidence with fewer inputs than the Gate Runner uses,
so fresh evidence with dependency locks, configuration, or selected tests can
be reported as stale.

## What Changes

- Generate adapters that require `mase context plan --change <change> --task
  <task> --json` (or capability form) before loading detailed rules and Skills.
- Make status freshness use the same fully scoped input set as Gate Runner.
- Preserve conservative failure behavior when gate definitions or test
  selection cannot be resolved.

## Impact

- Changes generated adapter text and the public status interpretation of
  existing automatic evidence.
- Does not remove gates, relax cache-key requirements, or alter test commands.
- No adopting product files or global installations are modified.
