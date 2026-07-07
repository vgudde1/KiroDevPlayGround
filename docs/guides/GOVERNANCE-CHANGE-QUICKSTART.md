# How Governance Standards Change — Quick Guide

**TL;DR:** The central team updates the rules. You get notified. You check if it affects you. If it does, you either comply or raise an exception. Here's how.

---

## The Simple Version

```
┌──────────────────────────────────────────────────────────────┐
│  Central team updates a steering file in the template repo    │
└──────────────────────────────┬───────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Teams get notified  │
                    │  (GitHub/Teams/email) │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Each project runs   │
                    │  compliance-assessment│
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
     ┌────────▼────────┐ ┌────▼─────┐ ┌────────▼────────┐
     │  Already        │ │  Small   │ │  Can't comply   │
     │  compliant      │ │  change  │ │  right now      │
     │                 │ │  needed  │ │                 │
     │  ✅ Done        │ │  🔧 Fix  │ │  📋 Exception  │
     └─────────────────┘ └──────────┘ └─────────────────┘
```

---

## Who Changes What

| What | Who can change it | How |
|------|-------------------|-----|
| **Steering standards** (the 14 `.kiro/settings/` files) | Central team (Architecture + Security) | PR to template repo, merged to main |
| **Approved actions list** | Platform Team | Via `patching-review` skill → update `approved_actions.json` |
| **Pipeline gates** (what blocks a PR) | Central team | Update workflow files in template repo |
| **Vulnerability SLAs** | Security Team + CISO | Update `vulnerability-management-standards.md` |
| **Technology placement rules** | Architecture Team | Update `technology-placement-steering-standards.md` |
| **Your project's exception** | Your Tech Lead + Security Architect | Architecture decision in your ADD |

---

## What Happens When Standards Change

### Step 1: Central team makes the change

They update a steering file (e.g. add a new mandatory requirement) and merge it to main in the template repo.

### Step 2: You get notified

Via GitHub notification, Teams, or email. The notification says what changed and why.

### Step 3: You assess the impact

Open Kiro CLI in your project and run:

```
Assess my project's compliance against the updated steering standards
```

Kiro runs the `compliance-assessment` skill which:
- Compares your project against the new requirements
- Identifies gaps
- Produces a **Steering Change Impact Assessment** document

### Step 4: You act on it

| Assessment result | What you do |
|---|---|
| **Already compliant** | Nothing. Document it in the assessment. |
| **Small change needed** | Make the change. Include the assessment in your PR. |
| **Major rework needed** | Plan it into your backlog. Raise a temporary exception if needed. |
| **Cannot comply (technical/business reason)** | Raise an exception (see below). |

### Step 5: ARB reviews

The Architecture Review Board reviews impact assessments and approves/rejects exceptions.

---

## How to Raise an Exception

If you can't comply with a standard, you don't just ignore it — you document why.

### What you need

1. **Create an architecture decision** in your ADD (Section 2) with:
   - Which standard you're deviating from
   - Why you can't comply
   - What compensating controls you have instead
   - When you'll be able to comply (sunset date)

2. **Get approval** at the right level:

| Standard type | Approver |
|---|---|
| Tech choice deviation | Tech Lead (team-level) or Solution Architect (cross-team) |
| Security standard deviation | Security Architect |
| Data protection deviation | Security Architect (commercially sensitive) or CISO (customer/secret) |
| Pipeline gate bypass | Security Architect |
| Production deploy with known vulns | CISO |
| Critical security requirement | CISO + Technical Director |

3. **Set a sunset date** — max 90 days, renewable once.

4. **Quarterly review** will check: has this expired? Has it been resolved?

---

## How Template-Sync Keeps You Honest

Your repo has a `template-sync.yml` workflow that runs **weekly**. It:

1. Checks your GitHub Actions versions against the central `approved_actions.json`
2. Flags drift as a GitHub issue if your versions are behind

This doesn't auto-update your code — it just tells you when you've drifted so you can act.

---

## Version Numbering for Standards

| Version change | Means | Example |
|---|---|---|
| 1.0 → 1.1 (minor) | Clarification, new sub-section, non-breaking | "Added guidance on Gradle lock files" |
| 1.1 → 2.0 (major) | New mandatory requirement, breaking change | "All projects must now generate SBOMs" |

Major bumps are what trigger the compliance-assessment flow. Minor bumps are informational.

---

## If You're on the Central Team (Changing Standards)

1. **Create a PR** updating the steering file in the template repo
2. **Bump the version** (header AND footer — Kiro enforces this)
3. **Merge to main**
4. **Notify teams** — state what changed, whether it's major/minor, deadline for compliance
5. **Wait for impact assessments** — teams submit via ARB
6. **Review exceptions** — approve/reject with rationale

### Adding a completely new standard

1. Create a new `.md` file in `.kiro/settings/` — Kiro picks it up automatically
2. Follow the same notification flow
3. Give teams reasonable time to comply (typically one sprint for minor, one quarter for major)

---

## Quick Reference — "What do I do when..."

| Scenario | Action |
|----------|--------|
| Got notified of a steering update | Run `compliance-assessment` in Kiro |
| Assessment says I'm already compliant | File the assessment, no code changes needed |
| Assessment says I need to change something | Plan the work, make the change, include assessment in PR |
| I can't comply and need an exception | Create architecture decision in ADD, get approver sign-off, set sunset date |
| My exception is about to expire | Either fix it or get renewal approval (one renewal max) |
| I want to propose a standard change | Raise a GitHub issue on the template repo with your proposal |
| Template-sync says my actions are outdated | Update to approved versions or raise an exception |

---

## Where to Find More

| Question | Document |
|---|---|
| Full exception process details | Each steering file has an "Exception Process" section |
| How to run compliance-assessment | `.kiro/skills/compliance-assessment/SKILL.md` |
| Impact assessment template | `docs/requirements/STEERING-CHANGE-IMPACT-TEMPLATE.md` |
| Who approves what | `security-governance-standards.md` |
| Dependency/actions changes | [Dependency Management Quickstart](DEPENDENCY-MANAGEMENT-QUICKSTART.md) |
| Platform team process | [Platform Team Guide](PLATFORM-TEAM-GUIDE.md) (template repo only) |
