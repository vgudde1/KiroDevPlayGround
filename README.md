# SecureByDesign

> **📋 If you're reading this and you're not working on the Book of Guidance itself**, you either haven't run `init-project.py` yet (which replaces this README with your project's own), or you've navigated to the central template. See the [Developer Guide](docs/guides/DEVELOPER-GUIDE.md) to get started.

SecureByDesign is a template repository that gives your teams three things: **Kiro steering files** (`.kiro/settings/`) — 14 markdown files that guide AI-assisted development against your security, architecture, and engineering standards; **Terraform security baseline modules** (`modules/`) — deploy mandatory AWS and/or Azure security services in one `terraform apply`; and **GitHub Actions reusable workflows** (`.github/workflows/`) — security scanning gates that any project repo can call. When a developer creates a new project from this template, every Kiro-assisted session automatically follows your CAF Secure by Design standards.

---

## Getting Started

| I am... | Guide |
|---|---|
| A developer starting a project | [Developer Guide](docs/guides/DEVELOPER-GUIDE.md) |
| On the platform team | [Platform Team Guide](docs/guides/PLATFORM-TEAM-GUIDE.md) |
| Managing dependencies or actions | [Dependency & Actions Runbook](docs/guides/DEPENDENCY-ACTIONS-RUNBOOK.md) |

---

## Repository Structure

```
.kiro/
├── agents/            # Pre-configured AI agents (governed-builder, reviewer, deployer, onboarding)
├── settings/          # 14 steering files Kiro reads automatically
├── patterns/          # Advisory architecture patterns (single-table DynamoDB, data contracts, etc.)
├── skills/            # Invocable workflows (design-phase, build-order, etc.)
├── powers/            # Context loading + MCP governance tools
└── hooks/             # Auto-firing validations on file events + agent hook scripts
modules/
├── security-baseline/       # AWS security services (GuardDuty, Security Hub, etc.)
├── azure-security-baseline/ # Azure security services (Defender, Sentinel, etc.)
├── org-policies/            # AWS Organisation SCPs and RCPs
├── budget-control/          # AWS Budget alerts
└── azure-budget-control/    # Azure Consumption Budget alerts
.github/
├── workflows/         # CI, security scanning, DAST, CodeQL, Dependabot auto-merge
└── scripts/           # Control validation, design automation
scripts/
├── deploy-baseline.sh   # Interactive: creates state store, generates main.tf, deploys
└── validate-baseline.sh # Checks all security services are active post-deploy
docs/
├── guides/            # Developer Guide, Platform Team Guide
├── requirements/      # Requirements templates, project config
├── compliance/        # Control-standard mapping (CSV + MD)
└── decisions/         # Steering impact assessments, historical decisions
```

---

## Note

Running `./init-project.sh` (macOS/Linux) or `python init-project.py` (Windows) replaces this README with a project-specific one and generates `project-config.yaml`.

---

**Version:** 1.7 | **Last Updated:** June 28, 2026
