# ADR: Supporting Both Kiro IDE and Kiro CLI

**Status:** Accepted  
**Date:** 2026-06-05  
**Author:** Graham Parkes  
**Context:** SecureByDesign / KiroBookOfGuidance

---

## Problem Statement

Team members use two different Kiro products against the same repository:

- **Kiro CLI** — reads governance standards from `.kiro/settings/`, invokes skills from `.kiro/skills/`, and uses powers from `.kiro/powers/`
- **Kiro IDE** — reads steering from `.kiro/steering/`, runs its own spec-driven workflow (requirements → design → tasks in `.kiro/specs/`), and does not auto-invoke CLI skills

Without intervention, Kiro IDE users unknowingly bypass enterprise governance standards because:

1. Kiro IDE looks for steering in `.kiro/steering/`, not `.kiro/settings/`
2. Kiro IDE's built-in spec workflow does not discover or invoke CLI skills
3. Feature specs generated in `.kiro/specs/` have no awareness of system-level requirements in `docs/requirements/`

## Known Issue

Kiro IDE has a confirmed bug ([kirodotdev/Kiro#884](https://github.com/kirodotdev/Kiro/issues/884)) where `fileMatch` inclusion steering files do not work in Spec mode. Only `inclusion: always` is reliable during spec generation. This constrains our approach to using always-included steering for governance enforcement.

## Decision

Add a `.kiro/steering/project-governance.md` file with `inclusion: always` that bridges the gap between the two tools.

### What the steering file does

1. **References 3 core standards** via `#[[file:...]]` so they are always in the IDE's context:
   - `project-rules.md` — coding standards, patterns, approved actions
   - `technical-steering-standards.md` — approved languages, frameworks, runtimes
   - `data-protection-standards.md` — data classification, encryption, key management

2. **Instructs the IDE to follow skills** when relevant work is detected:
   - `design-phase` — 12 mandatory deliverables with gates
   - `build-order` — data contract → pipeline → infra → backend → frontend
   - `security-review` — pre-deployment checklist

3. **Points at system requirements** in `docs/requirements/` so feature specs in `.kiro/specs/` do not contradict approved NFRs

### What it does NOT do

- Does not duplicate the 14 settings files into `steering/` (avoids maintenance drift)
- Does not load domain-specific standards always-on (security monitoring, incident response, vulnerability management, placement) — these are loaded on-demand by powers when keywords trigger
- Does not replace the IDE's spec workflow — it augments it with governance context

## Alternatives Considered

| Option | Rejected Because |
|--------|-----------------|
| Rename `.kiro/settings/` → `.kiro/steering/` | Breaking change for CLI agent config; settings also contains `mcp.json` which must stay at that path |
| Duplicate files into both directories | Maintenance drift; two copies of 14 files |
| Only use powers for governance | Powers are keyword-triggered; if the IDE's spec workflow doesn't hit the right keywords, governance is missed |
| Rely on users knowing to ask | Tribal knowledge; new team members won't know the skills exist |

## Structure

```
.kiro/
├── settings/          # 14 steering files (CLI reads these + IDE via file references)
├── steering/          # IDE bridge file (always-included, references settings + skills)
│   └── project-governance.md
├── skills/            # Invocable workflows (both CLI and IDE when instructed)
├── powers/            # MCP tools + selective context loading
├── hooks/             # Auto-firing validations
└── specs/             # Kiro IDE feature specs (generated per-feature)
```

## Verification

To confirm the steering file is working in Kiro IDE:

1. Check the Steering panel — `project-governance.md` should be listed
2. Ask the IDE to design a solution — it should follow the 12-deliverable sequence without being told
3. Ask it to suggest an unapproved technology — it should push back per technical-steering-standards
4. Create a spec — it should reference data classification requirements from data-protection-standards

## Consequences

- IDE users get governance guardrails without needing to know what to ask for
- CLI users are unaffected (CLI agent config still reads from `settings/`)
- Context window cost: 3 settings files + 3 skill files always loaded in IDE (acceptable given powers handle the rest selectively)
- If Kiro IDE fixes the `fileMatch` bug (#884), we could make skill loading conditional rather than always-on, reducing context usage

## Related

- [kirodotdev/Kiro#884](https://github.com/kirodotdev/Kiro/issues/884) — fileMatch steering broken in Spec mode
- [kirodotdev/Kiro#5490](https://github.com/kirodotdev/Kiro/issues/5490) — undocumented `.config.kiro` file
- `.kiro/steering/project-governance.md` — the implementation
