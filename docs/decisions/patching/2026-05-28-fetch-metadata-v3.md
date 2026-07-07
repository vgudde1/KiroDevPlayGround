# Patching Decision: dependabot/fetch-metadata v2 → v3.1.0

**Date:** 2026-05-28  
**Status:** Pending Approval  
**Author:** Platform Team (AI-assisted review via patching-review skill)  
**Triggered by:** Dependabot PR on KiroBookOfGuidance

---

## Summary

Dependabot proposes upgrading `dependabot/fetch-metadata` from v2 to v3.1.0. This is a major version bump driven by the Node.js 20 deprecation. v2 will stop working on June 2, 2026 when GitHub forces Node.js 24 on all runners.

---

## Triage

| Attribute | Value |
|---|---|
| Action | `dependabot/fetch-metadata` |
| Current approved | v2 (`21025c705c08248db411dc16f3619e6b5f9ea21a`) |
| Proposed | v3.1.0 |
| Bump type | Major |
| Template uses | v2 in `dependabot-auto-merge.yml` |

---

## Research

| Attribute | Finding |
|---|---|
| Publisher | GitHub/Dependabot (first-party, `dependabot/` org) |
| Release date | v3.1.0 released Apr 20, 2026 |
| SHA verified | `25dd0e34f4fe68f24cc83900b1fe3fe149efef98` ✅ (commit, verified via GitHub API) |
| Breaking changes | **Node 24 runtime** — no functional breaking changes to inputs/outputs |
| Security impact | Neutral — same metadata extraction logic |
| New features in v3 | None significant — runtime upgrade only |
| Deprecation urgency | **Critical** — v2 uses Node.js 20 which is deprecated. GitHub will force Node.js 24 on **June 2, 2026** (5 days away). After that date, v2 may not work. |
| Inputs/outputs | Identical to v2 — `update-type`, `dependency-names`, `dependency-type` all unchanged |
| Template usage | `dependabot-auto-merge.yml` — uses `steps.metadata.outputs.update-type == 'version-update:semver-patch'` |
| Impact on template | **None** — same outputs, same behaviour |
| Downstream impact | **None** — drop-in replacement |

---

## Risk Assessment

**Risk: LOW ✅**

- First-party GitHub publisher (trusted)
- No functional breaking changes — Node runtime upgrade only
- Same inputs and outputs as v2
- Template usage pattern (`update-type` output) is unchanged
- **Urgent** — v2 will break in 5 days

---

## Recommendation

**Approve immediately.** This is a mandatory upgrade — v2 will cease functioning on June 2, 2026.

### Changes required

**`approved_actions.json`:**
```json
{ "action": "dependabot/fetch-metadata", "version": "v3.1.0", "sha": "25dd0e34f4fe68f24cc83900b1fe3fe149efef98" }
```

**Template workflow update:**
```
.github/workflows/dependabot-auto-merge.yml:
  dependabot/fetch-metadata@21025c705c08248db411dc16f3619e6b5f9ea21a # v2
  →
  dependabot/fetch-metadata@25dd0e34f4fe68f24cc83900b1fe3fe149efef98 # v3.1.0
```

### Downstream communication

No advisory needed — drop-in replacement with no breaking changes. The `template-sync.yml` workflow will notify downstream repos automatically.

---

## Approval

- [ ] Platform Team Lead approved
- [ ] Template workflow updated
- [ ] `approved_actions.json` updated
- [ ] Downstream repos notified (via template-sync)

---

**Document Version:** 1.0
