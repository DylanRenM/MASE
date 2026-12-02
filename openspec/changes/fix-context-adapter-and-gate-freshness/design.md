## Decisions

### Adapter routing

The adapter names a mandatory change-scoped context-plan command and directs
the agent to load only the returned references plus rules/Skills explicitly
routed by the packet. The canonical rule source remains authoritative.

### Single freshness input builder

Gate Runner already derives inputs from declared inputs, dependency locks,
fixtures, configuration, impact artifacts, and dynamically selected test
selectors. That derivation will be exposed as one internal helper and reused
by state inspection, preventing the two paths from drifting.

If planning those inputs raises a governance error, status retains its current
resilient fallback to evidence-recorded inputs; project diagnostics still
surface the underlying invalid definition.

## Verification

- Adapter rendering test asserts the context-plan command and scoped-loading
  instruction.
- Gate test executes a dynamically selected gate with lock/config inputs and
  confirms unchanged evidence is reported passed, then confirms a selected
  test mutation makes it stale.
