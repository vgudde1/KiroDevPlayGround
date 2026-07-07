# ADR: Patterns as Reference Content, Not Process Automation

**Status:** Accepted  
**Date:** 2026-06-28  
**Author:** Graham Parkes  
**Context:** SecureByDesign / KiroBookOfGuidance

---

## Problem Statement

We have a growing library of architecture pattern guides (ELI5-style documents explaining when and how to apply specific patterns like single-table DynamoDB, immutable records, ReAct agents, data contracts, etc.). These patterns need to be available in two contexts:

1. **ArchAssessor** — to check whether submitted ADDs have considered applicable patterns
2. **Kiro (all modes)** — to guide architects during design and build

The question is: what mechanism delivers these patterns to users?

Options considered:
- A new `pattern-advisor` skill with trigger logic and per-mode integration
- A new power that detects keywords and loads relevant patterns
- Patterns as passive reference content with minimal integration

## Decision

**Patterns are reference content, not process automation.** They live in `.kiro/patterns/`, sync to the ArchAssessor KB bucket, and are referenced by one line in existing skills. No new skill, no new power, no trigger logic.

### Implementation

1. `.kiro/patterns/` directory holds pattern guides (markdown)
2. Deploy scripts sync this directory to the KB bucket (alongside `.kiro/settings/`)
3. The `design-phase` skill gets one added line: "When making architecture decisions, check `.kiro/patterns/` for applicable guidance"
4. The `build-order` skill gets one added line: "When implementing, check `.kiro/patterns/` for applicable guidance"
5. No automated detection, no keyword triggers, no per-mode hooks

### How patterns surface in practice

| Mode | How the architect gets pattern guidance |
|---|---|
| Spec-led / Design-phase | Skill says "check patterns" → architect asks Kiro or reads the file |
| Build-order | Skill says "check patterns" → architect asks Kiro or reads the file |
| Vibe coding | Architect asks "is there a pattern for X?" → Kiro reads the file |
| Governed-builder | Agent reads applicable pattern when making a design choice (it's in the repo) |
| ArchAssessor | KB surfaces pattern in research → assessor checks if ADD aligns |

## Alternatives Rejected

### Pattern-advisor skill (with trigger table and per-mode integration)

Would add:
- A SKILL.md with keyword-to-pattern matching logic
- Integration hooks into design-phase, build-order, design-governance-sync
- Trigger conditions per workflow mode
- Pattern inventory maintenance

**Rejected because:**
- Adds a layer of mechanism that doesn't proportionally increase value
- Requires maintaining a trigger table as patterns are added
- A new team member would need to understand the trigger system to extend it
- Achieves the same outcome as "check patterns" + human/AI judgment, but with more moving parts

### Power with keyword detection

Would load specific pattern files into context when conversation mentions DynamoDB, audit, agents, etc.

**Rejected because:**
- Powers currently handle platform-specific standards (AWS, Azure, AI) — mixing advisory patterns into the same mechanism blurs the distinction between mandatory and recommended
- Keyword detection is fragile (does "table" mean DynamoDB or HTML table?)
- Patterns are short enough that an architect can ask Kiro to read a specific one when needed

## Consequences

### Positive
- Zero added complexity to the template
- New patterns are added by dropping a file — no config update
- Clear separation: standards are enforced, patterns are advisory
- ArchAssessor gets patterns automatically via KB sync
- No new mental model for template users to learn

### Negative
- Patterns won't be auto-surfaced — architects need to know to ask or check
- The "check patterns" line in skills is easy to skip
- No enforcement that an ADD considered applicable patterns

### Accepted Trade-off
We accept that patterns are **pull-based** (architect asks) rather than **push-based** (system suggests). The mitigation is that ArchAssessor acts as the safety net — if an ADD should have applied a pattern and didn't, the assessment will flag it because the KB contains the pattern guidance.

---

## Related

- `.kiro/patterns/` — pattern directory (created by this decision)
- `docs/guides/eli5-architecture-team-guide.md` (ArchAssessor) — explains how KB patterns work
- `.kiro/skills/design-phase/SKILL.md` — add "check patterns" reference
- `.kiro/skills/build-order/SKILL.md` — add "check patterns" reference
