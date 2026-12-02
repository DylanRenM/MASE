## Decision

`frontend-degisn` is the sole frontend Skill router. It has three explicit
modes: reference prototype, production Web UI, and native UI handoff. Prototype
work prioritizes flow coverage and requirements confirmation; production UI
selects a deliberate visual direction appropriate to the product type while
preserving accessibility, responsive behavior, and MASE verification routes.

The former names are removed rather than retained as aliases: aliases would
remain independently discoverable and recreate the dual-prompt problem. This
is an intentional, versioned migration of the framework's Skill contract.

## Verification

- Assert the new packaged Skill includes all three modes and its frontmatter.
- Assert neither legacy directory nor distribution entry remains.
- Run distribution integrity and relative-link checks.
