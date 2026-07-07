# Patching Review — Dependabot PRs (June 19, 2026)

**Reviewer:** Kiro (patching-review skill)  
**Date:** June 19, 2026  
**PRs Reviewed:** #22, #26, #27, #29

---

## Summary

| PR | Action | Bump | Type | SHA Verified | Decision |
|---|---|---|---|---|---|
| #29 | `github/codeql-action` | 4.36.0 → 4.36.2 | Patch | ✅ `8aad20d1...` | **APPROVE** |
| #27 | `aws-actions/configure-aws-credentials` | 6.1.2 → 6.2.0 | Minor | ✅ `e7f100cf...` | **APPROVE** |
| #26 | `actions/checkout` | 6.0.2 → 6.0.3 | Patch | ✅ `df4cb1c0...` | **APPROVE** |
| #22 | `actions/create-github-app-token` | v2 → v3 | **MAJOR** | ✅ `bcd2ba49...` | **APPROVE WITH CHANGES** |

---

## PR #29 — `github/codeql-action` 4.36.0 → 4.36.2

**Update type:** Patch  
**Files changed:** `codeql.yml`, `security-scan.yml`  
**SHA verified:** `8aad20d150bbac5944a9f9d289da16a4b0d87c1e` ✅ (dereferenced from annotated tag)

**Changes in release:**
- Cache CodeQL CLI version information across steps (performance)
- Exponential backoff when polling SARIF processing status (reliability)
- Updated default CodeQL bundle to v2.25.6

**Breaking changes:** None  
**Risk:** Low — internal performance/reliability improvements only  
**Decision:** APPROVE — merge via `gh pr merge --squash 29`

**Post-merge action:** Update `project-rules.md` and `approved_actions.json`:
- SHA: `7211b7c8077ea37d8641b6271f6a365a22a5fbfa` → `8aad20d150bbac5944a9f9d289da16a4b0d87c1e`
- Version: `v4.36.0` → `v4.36.2`

---

## PR #27 — `aws-actions/configure-aws-credentials` 6.1.2 → 6.2.0

**Update type:** Minor  
**Files changed:** `design-automation.yml`  
**SHA verified:** `e7f100cf4c008499ea8adda475de1042d6975c7b` ✅ (lightweight tag, direct commit)

**Changes in release:**
- Additional session tags added by default (feature)
- More retry logic and better logging (reliability)

**Breaking changes:** None  
**Risk:** Low — additive features, no API changes. Session tags are informational.  
**Decision:** APPROVE — merge via `gh pr merge --squash 27`

**Post-merge action:** Update `project-rules.md` and `approved_actions.json`:
- SHA: `7474bc4690e29a8392af63c5b98e7449536d5c3a` → `e7f100cf4c008499ea8adda475de1042d6975c7b`
- Version: `v4` → `v6.2.0` (note: project-rules.md currently says `v4` which is outdated — update to `v6.2.0`)

---

## PR #26 — `actions/checkout` 6.0.2 → 6.0.3

**Update type:** Patch  
**Files changed:** `ci.yml`, `codeql.yml`, `design-automation.yml`, `security-scan.yml`, `template-sync.yml`  
**SHA verified:** `df4cb1c069e1874edd31b4311f1884172cec0e10` ✅ (dereferenced from annotated tag)

**Changes in release:**
- Fix checkout init for SHA-256 repositories
- Expanded merge commit SHA regex with SHA-256 test cases

**Breaking changes:** None  
**Risk:** Low — bug fix for SHA-256 repo support (future-proofing)  
**Decision:** APPROVE — merge via `gh pr merge --squash 26`

**Post-merge action:** Update `project-rules.md` and `approved_actions.json`:
- SHA: `de0fac2e4500dabe0009e67214ff5f5447ce83dd` → `df4cb1c069e1874edd31b4311f1884172cec0e10`
- Version: `v6.0.2` → `v6.0.3`

---

## PR #22 — `actions/create-github-app-token` v2 → v3

**Update type:** MAJOR  
**Files changed:** `template-sync.yml`  
**SHA verified:** `bcd2ba49218906704ab6c1aa796996da409d3eb1` ✅ (lightweight tag, direct commit)

**Changes in v3.0.0:**
- Node 24 support (runner requirement)
- Custom proxy handling removed — must set `NODE_USE_ENV_PROXY=1` if using HTTP_PROXY/HTTPS_PROXY
- Requires Actions Runner v2.327.1+

**Breaking changes:**
1. **Proxy:** If your runners use HTTP_PROXY/HTTPS_PROXY, you must add `env: NODE_USE_ENV_PROXY: "1"` to the step
2. **Runner version:** Requires runner ≥ v2.327.1 (GitHub-hosted runners already meet this)

**Risk assessment:**
- The template uses GitHub-hosted runners (runner version: ✅)
- The `template-sync.yml` step using this action has `continue-on-error: true` (low blast radius)
- No proxy configuration is used in our workflows (proxy change: N/A)

**Decision:** APPROVE WITH CHANGES
- The PR uses `@v3` (tag-only, no SHA pin). Per `project-rules.md`, actions must be pinned to full commit SHA.
- After merge, update the reference to `@bcd2ba49218906704ab6c1aa796996da409d3eb1 # v3`

**Post-merge action:**
1. Add to `project-rules.md` approved actions table:
   - `actions/create-github-app-token` | `v3` | `bcd2ba49218906704ab6c1aa796996da409d3eb1`
2. Add to `approved_actions.json`
3. Pin the SHA in `template-sync.yml` (Dependabot only updated the tag, not the SHA)

---

## Merge Order

Merge in this order to avoid conflicts:

1. PR #26 (`actions/checkout`) — touches most files
2. PR #29 (`github/codeql-action`) — touches `codeql.yml` (may conflict with #26 on that file)
3. PR #27 (`aws-actions/configure-aws-credentials`)
4. PR #22 (`actions/create-github-app-token`) — requires follow-up SHA pin

---

## Post-Merge Checklist

- [ ] Update `project-rules.md` approved actions table (4 entries)
- [ ] Update `.kiro/powers/enterprise-governance/server/data/approved_actions.json` (4 entries)
- [ ] Pin SHA in `template-sync.yml` for `actions/create-github-app-token` (PR #22 uses tag only)
- [ ] Run `pytest tests/` to confirm MCP server golden tests still pass after `approved_actions.json` update
- [ ] Trigger template-sync to propagate new approved versions to downstream repos
