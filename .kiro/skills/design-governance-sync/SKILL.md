---
name: design-governance-sync
description: Sync governance deliverables from a Kiro IDE spec design.md. Use when you have a design.md from the IDE spec workflow and need to produce governance documents, resync after vibing, or check compliance gaps.
---

## Purpose

This skill bridges the Kiro IDE spec workflow with the enterprise governance deliverables. It reads `.kiro/specs/*/design.md` as the source of truth (treating it as the ADD) and produces the additional governance documents that the design-phase requires.

**Run this skill when:**
- A spec's design.md is complete and you need governance docs
- You've vibed changes into design.md and need to resync
- You want a gap analysis before ARB submission

**This skill is idempotent** — safe to run repeatedly. Existing documents are updated, not duplicated.

---

## Step 1: Locate the Active Spec

Find the most recently modified `design.md` in `.kiro/specs/*/design.md`. If multiple specs exist, ask the architect which one to sync.

**Date handling:** All generated documents must use the actual current date. Check system time — do not fabricate or guess dates.

Confirm: "I will sync governance documents from `.kiro/specs/{spec-name}/design.md`. Proceed?"

---

## Step 2: Gap Analysis

Read the design.md and compare its content against the 12 mandatory design-phase deliverables. For each, determine:

| # | Deliverable | Status |
|---|---|---|
| 1 | ADD (Architecture Design Document) | design.md IS the ADD — check for missing sections including Section 2 (Architecture Decisions) and Appendix A (Standards-Driven Decisions) |
| 2 | STRIDE Threat Model | Check for threat/security analysis; generate if absent |
| 3 | DREAD Risk Assessment | Check for risk scoring; generate if absent |
| 4 | C4 Diagrams | Check for architecture diagrams in design.md |
| 5 | UI/UX Design | Check for frontend/UI sections; skip if backend-only |
| 6 | Deployment Prerequisites | Check for deployment info; generate if absent |
| 7 | Deployment Checklist | Generate from deployment architecture section |
| 8 | Observability Summary | Check for monitoring/logging sections; extract or generate |
| 9 | Data Contract | Extract entity mappings to `.kiro/steering/data-contract.md` |
| 10 | Operations & Recovery | Generate from resilience/error handling sections |
| 11 | Agent Job Spec | Only if agentic; skip otherwise |
| 12 | Correctness Properties | Check for properties/testing section; extract or generate |

---

## Step 3: Produce Documents

For each deliverable, apply the appropriate action:

### Extract (content exists in design.md)
Copy the relevant sections into the standalone governance document. Reformat to match the governance template. Do NOT remove the content from design.md.

- Architecture Decisions → remain in design.md as Section 2 (no separate file needed)
- C4 diagrams → keep in design.md (they render there)
- Data contract → `.kiro/steering/data-contract.md` (field mapping table with classification, validation rules, error messages per build-order standard)
- Correctness properties → `docs/CORRECTNESS-PROPERTIES.md`

### Generate (content missing from design.md)
Generate fresh using the design.md context as input:

- STRIDE → `docs/security/STRIDE-{project}.md` (cover all trust boundaries visible in architecture)
- DREAD → `docs/security/DREAD-{project}.md` (score every STRIDE threat)
- Deployment Prerequisites → `docs/DEPLOYMENT-PREREQUISITES.md`
- Deployment Checklist → `docs/DEPLOYMENT-CHECKLIST.md`
- Observability Summary → `docs/OBSERVABILITY-SUMMARY.md`
- Operations & Recovery → `docs/OPERATIONS-RECOVERY-GUIDE.md`

### ADD Annex (partial gap in design.md)
If design.md is missing specific governance-required content but a separate document would duplicate most of it, produce an annex:

- `docs/architecture/ADD-ANNEX-{topic}.md`

Annex candidates:
- Error handling strategy (if not detailed in design.md)
- Testing strategy (if not detailed in design.md)
- Zero Trust (NIST 800-207) mapping (if not in security section)
- Cost estimate scenarios (if only single estimate provided)
- NFR targets (if not explicitly stated)

Each annex must state: "This annex supplements the ADD at `.kiro/specs/{spec-name}/design.md`"

---

## Step 4: Recommendations Document

Always produce `docs/DESIGN-GOVERNANCE-RECOMMENDATIONS.md` (regenerated fresh on every run).

This document lists items the architect should address by vibing changes into design.md:

```markdown
# Design Governance Recommendations

**Spec:** {spec-name}
**Generated:** {date}
**Status:** Review required before ARB submission

## Blocking (must resolve)

| # | Gap | Governance Requirement | Suggested Action |
|---|-----|----------------------|------------------|
| 1 | {description} | {which standard requires it} | {what to add/change in design.md} |

## Advisory (recommended)

| # | Observation | Rationale | Suggested Action |
|---|-------------|-----------|------------------|
| 1 | {description} | {why it matters} | {recommendation} |

## Architecture Decision Candidates

Items that may warrant an architecture decision record in ADD Section 2:

| # | Decision Needed | Context | Options to Consider |
|---|-----------------|---------|---------------------|
| 1 | {decision} | {why} | {alternatives} |
```

**Blocking items** include:
- Missing STRIDE coverage for identified trust boundaries
- DREAD scores missing for critical threats
- Data fields without classification
- No cost estimate
- No ZTA mapping for security section
- Missing validation rules on user-input fields

**Advisory items** include:
- Edge cases not enumerated in correctness properties
- Single-scenario cost estimate (should have 3)
- No circuit breaker strategy for external dependencies
- Observability gaps (missing alerting thresholds)

**Architecture decision candidates** include:
- Technology choices not covered by existing decisions in ADD Section 2
- Deviations from technical-steering-standards without justification
- Trade-offs identified during STRIDE/DREAD that need a decision

---

## Step 5: Summary

After all documents are produced, output a summary:

```
## Sync Complete

**Documents created/updated:**
- [list of files written]

**Documents unchanged (already in sync):**
- [list of files skipped]

**Recommendations:** X blocking, Y advisory, Z architecture decision candidates
→ Review docs/DESIGN-GOVERNANCE-RECOMMENDATIONS.md

**Next steps:**
1. Review recommendations and vibe changes into design.md as needed
2. Re-run this skill to resync after changes
3. Submit to ARB when 0 blocking items remain
```

---

## Re-run Behaviour

When re-running:
- **Standalone docs (STRIDE, DREAD, etc.):** Regenerate if design.md has been modified since the doc was last written. Otherwise skip.
- **Data contract:** Always resync (field mappings may have changed).
- **Recommendations:** Always regenerate fresh (point-in-time gap analysis).
- **ADD Annexes:** Regenerate if the gap still exists. Delete the annex if design.md now covers the content.

---

## References

- Design-phase deliverables: `.kiro/skills/design-phase/SKILL.md`
- Build-order data contract: `.kiro/skills/build-order/SKILL.md`
- Core standards: `.kiro/settings/project-rules.md`, `.kiro/settings/technical-steering-standards.md`, `.kiro/settings/data-protection-standards.md`
- Design-phase-automation: `.kiro/settings/design-phase-automation.md`
