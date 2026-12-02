---
name: frontend-degisn
description: Design and implement reference prototypes, production Web interfaces, and native UI handoffs. Use for web components, pages, applications, visual redesigns, UI prototypes, dashboards, landing pages, and other frontend work that needs intentional visual direction, responsive behavior, accessibility, and test handoff.
---

# Frontend Degisn

Choose one mode before designing. Do not load a second frontend design Skill.

## Reference prototype

Use for requirements confirmation. Agent 2 owns the prototype and records the
flow, user-visible states, accessibility considerations, and unresolved choices.

- Cover normal, empty, loading, error, validation, permission, destructive, and
  success states that apply to the flow.
- Make navigation, primary actions, keyboard behavior, focus order, and recovery
  paths observable enough for confirmation.
- Use minimal implementation; visual polish is secondary to interaction coverage.
- Treat the accepted requirements Spec as authoritative. Update a conflicting
  prototype rather than inferring requirements from its markup.
- Hand off approved behavior as flows and scenario acceptance cases.

## Production Web UI

Use for Web components, pages, applications, and visual redesigns. Agent 3
implements within the accepted behavior and impact boundary; Agent 2's confirmed
prototype remains the interaction reference.

Start by identifying the audience, primary task, information density, existing
design system, and a deliberate visual direction. Match the direction to the
product instead of applying a house style.

- For operational tools, lead with the working surface: navigation, status,
  filters, tables, charts, task context, and clear actions. Keep information
  dense but scannable; use cards only when they frame a real interaction.
- For branded, editorial, venue, or product experiences, establish one strong
  visual anchor in the first viewport. Make the brand or product unmistakable,
  use relevant imagery that reveals the subject, and give each section one job.
- Build hierarchy with composition, type, spacing, contrast, alignment, and
  purposeful color before adding decorative chrome. Avoid generic card mosaics,
  decorative gradients, filler copy, and competing focal points.
- Implement responsive layouts with stable dimensions for fixed-format controls.
  Make controls functional, use familiar icons with tooltips where appropriate,
  preserve legible contrast, and support keyboard and screen-reader use.
- Use motion only when it clarifies hierarchy or feedback; respect reduced-motion
  preferences and keep interactions fast on mobile.
- Reuse the repository's components, tokens, icons, and interaction patterns
  before adding new abstractions or assets.

## Native UI

Use the target platform's design reference and component conventions. Do not
translate an HTML prototype literally into native UI. Preserve the accepted flow,
state coverage, accessibility behavior, and platform navigation expectations.

## Verification handoff

Classify UI changes as presentation, interaction, or journey. Keep visual and
interaction assertions focused on the accepted behavior. Route browser UI
contract, P0 journey, and sandbox-restoration policy to `webapp-testing`; this
Skill does not replace its test ownership or MASE gates.
