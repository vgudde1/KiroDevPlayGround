# How Dependency Management Works — Quick Guide

**TL;DR:** Patches to libraries auto-merge. Patches to pipelines and containers need a human. Major bumps always need a human. Here's who does what.

---

## The Simple Version

```
┌─────────────────────────────────────────────────────────────┐
│                    Dependabot opens a PR                      │
└──────────────────────────────┬──────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │  What kind of file? │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
     ┌────────▼────────┐ ┌────▼─────┐ ┌────────▼────────┐
     │ App dependency  │ │ Workflow │ │   Dockerfile    │
     │ (package.json,  │ │ (.yml)   │ │   (digest)      │
     │  pom.xml, etc.) │ │          │ │                 │
     └────────┬────────┘ └────┬─────┘ └────────┬────────┘
              │                │                │
     ┌────────▼────────┐ ┌────▼─────────────────▼───────┐
     │  Is it a patch? │ │ ALWAYS requires manual merge │
     └────────┬────────┘ │ (issue created for you)      │
              │           └──────────────────────────────┘
       ┌──────┴──────┐
       │             │
  ┌────▼────┐  ┌─────▼──────┐
  │  Patch  │  │ Minor/Major│
  │         │  │            │
  │ ✅ AUTO │  │ 👤 You     │
  │ MERGES  │  │ review it  │
  └─────────┘  └────────────┘
```

---

## Three Types of Change, Three Levels of Effort

| What changed | Example | What you do |
|---|---|---|
| **Library patch** (e.g. 2.1.0 → 2.1.1) | `requests`, `lodash`, `spring-boot` | **Nothing** — CI checks it and merges automatically |
| **Library minor/major** (e.g. 2.1 → 2.2 or 3.0) | Any app dependency | **Review the changelog**, check for breaking changes, merge when happy |
| **Pipeline/container change** | `actions/checkout`, `Dockerfile` base image | **Don't merge** — an issue is created. Follow the steps in the issue. |

---

## Who Does What

### If You're a Developer

| Situation | Your action |
|---|---|
| Patch PR merged automatically | Nothing. It passed CI. You're good. |
| Minor/major PR opened | Review changelog, test if needed, approve & merge |
| You want to add a NEW dependency | Check it's maintained, secure, and properly licensed. Document why in PR. Get Tech Lead approval. |
| Critical CVE alert on your project | Fix within 24 hours. Escalate if blocked. |
| Template-sync finds your actions are outdated | Update to match the approved version, or raise an exception |

### If You're on the Platform Team

| Situation | Your action |
|---|---|
| Issue created: "Manual merge required" | Run `patching-review` in Kiro, approve the decision doc, merge manually |
| Steering standards updated | Notify downstream teams. They run `compliance-assessment`. |
| New action version approved | Update `approved_actions.json` + `project-rules.md` in the template |
| Downstream team raises an exception | Review with Security Architect, approve/reject, set sunset date |

---

## What Protects You (Without You Doing Anything)

Every PR — including auto-merged patches — passes through these automated gates:

| Gate | What it catches |
|------|----------------|
| **Trivy SCA** | Known vulnerabilities in dependencies |
| **Trivy licence** | Licence violations (blocks CRITICAL) |
| **gitleaks** | Secrets accidentally committed |
| **CodeQL SAST** | Suspicious code patterns |
| **Lock file check** | Dependencies out of sync with manifest |
| **SBOM generation** | Records exactly what's in the build |

If any gate fails, the PR **cannot merge** — not even auto-merge.

---

## What If Something Goes Wrong

| Scenario | What happens |
|---|---|
| Malicious patch slips through | `git revert` restores the previous lock file instantly. SBOM tells you exactly what was affected. |
| Auto-merge broke something | Lock file is in git — roll back to previous commit. CI re-runs confirm it's clean. |
| You need to stop all updates for a package | Add a Dependabot `ignore` rule for that package. |
| You disagree with a standard | Create an architecture decision in your ADD, get approval at the right level, set a sunset date. |

---

## The One Rule

> **If it changes what CODE EXECUTES (pipelines, containers) → human reviews it.**
> **If it changes what LIBRARIES ARE INSTALLED (app deps) → CI reviews it.**

That's it. Everything else is details.

---

## Where to Find More

| Question | Document |
|---|---|
| Full process details | [Dependency & Actions Runbook](DEPENDENCY-ACTIONS-RUNBOOK.md) |
| Project setup | [Developer Guide](DEVELOPER-GUIDE.md) |
| Vulnerability SLAs | [Runbook Section 7](DEPENDENCY-ACTIONS-RUNBOOK.md#7-vulnerability-remediation-slas) |
| How to run patching-review | [Runbook Section 3](DEPENDENCY-ACTIONS-RUNBOOK.md#3-executable-infrastructure--manual-review-path) |
| Exception process | [Runbook Section 9](DEPENDENCY-ACTIONS-RUNBOOK.md#9-pipeline-security-gates) |
