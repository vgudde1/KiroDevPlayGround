# ADR: Complexity Governance — Content Over Mechanism

**Status:** Accepted  
**Date:** 2026-06-28  
**Author:** Graham Parkes  
**Context:** SecureByDesign / KiroBookOfGuidance

---

## Problem Statement

KiroBookOfGuidance has grown organically to include 7 skills, 5 powers, 17 steering files, 4 steering docs, and supports 5 distinct modes of use. Each addition was individually justified, but the cumulative complexity creates a risk: the governance framework itself becomes difficult to understand, extend, and onboard to.

Without a governing principle, new requirements (patterns, checklists, domain guides, compliance mappings) default to "add a new skill" or "add a new power" — incrementally increasing the surface area a team member must understand.

## Decision

**Prefer content over mechanism.** When extending KiroBookOfGuidance, default to adding files (standards, patterns, guides) rather than automation (skills, powers, triggers). New mechanism requires explicit justification.

### The Litmus Test

Before adding any new skill, power, or integration hook, answer three questions:

1. **Recurrence:** Does this solve a problem that's actually happened more than twice?
2. **Proportionality:** Can I achieve 80% of the value by adding one line to an existing skill instead of a new one?
3. **Clarity:** Would a new team member understand this without an explanation?

If any answer is "no," add content rather than mechanism.

### What This Means in Practice

| Need | Content approach (preferred) | Mechanism approach (requires justification) |
|---|---|---|
| New best practice guidance | Drop a markdown file in `.kiro/patterns/` or `.kiro/settings/` | New skill with trigger conditions |
| New compliance requirement | Add to existing standard document | New power or skill step |
| New platform rules | Add to existing `project-rules-{platform}.md` | New power |
| New review checklist | Add section to existing skill (security-review, design-phase) | New standalone skill |
| New workflow mode | Extend existing skill to handle the mode | New skill + governance.md integration |

### The Current Boundary

The system today:
- **7 skills** — design-phase, build-order, design-governance-sync, security-review, new-project, compliance-assessment, patching-review
- **5 powers** — aws-governance, azure-governance, design-governance, security-ops, enterprise-governance
- **17 steering files** — loaded always (3 core) or on-demand (14 via powers)

This is the upper bound of acceptable complexity. Growth from here should be predominantly in **file content**, not in the number of skills or powers.

## Consequences

### Positive
- Onboarding remains feasible (understand 7 skills, not 12)
- Adding a new pattern/standard is a 1-minute task (create file, commit)
- The template stays cloneable and immediately usable without a training course
- Reduces maintenance burden (fewer trigger conditions to debug)

### Negative
- Some guidance won't auto-surface — relies on architects knowing to look or ask
- ArchAssessor becomes the safety net for things Kiro didn't proactively suggest
- New skills/powers are still sometimes the right answer — this decision adds friction to creating them (intentionally)

### Review Trigger
If the same gap is raised three or more times across different projects (e.g., "architects keep missing the immutable records pattern"), that's evidence for elevating from content to mechanism. The threshold is deliberate: twice is coincidence, three times is a pattern.

---

## Related

- `ADR-patterns-as-reference-content.md` — first application of this principle
- `ADR-ide-cli-compatibility.md` — example of justified mechanism (solving a tooling gap, not a content gap)
