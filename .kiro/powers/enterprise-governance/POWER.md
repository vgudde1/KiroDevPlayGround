---
name: "enterprise-governance"
displayName: "Enterprise Governance (SecureByDesign)"
description: "Deterministic governance tools for technology placement, GitHub Actions validation, security requirements, data classification, and vulnerability SLAs"
keywords: ["governance", "placement", "security", "classification", "vulnerability", "sla", "github actions", "sha", "approved", "encrypt", "pii", "gdpr"]
author: "Platform Team"
---

# Enterprise Governance Power

Provides 5 deterministic MCP tools that enforce governance standards from the SecureByDesign steering files. These tools supplement (not replace) the steering files — they provide fast, consistent, structured answers for lookups and decision logic.

## Available Tools

| Tool | Purpose | Use when... |
|---|---|---|
| `validate_github_action` | Check if a GitHub Action is approved and get its pinned SHA | Writing or reviewing CI workflows |
| `get_vulnerability_sla` | Get remediation SLA, pipeline behaviour, and escalation for a CVSS score | Triaging vulnerabilities or setting pipeline gates |
| `classify_field` | Classify a data field and get encryption/isolation requirements | Designing data models or reviewing data contracts |
| `get_security_requirements` | Get mandatory security services and per-resource-type checklists | Building infrastructure or reviewing security posture |
| `get_placement_recommendation` | Get a hosting recommendation based on LOB, integrations, and data gravity | Deciding where to host a new workload |

## Data Source

Tool data is generated from the steering files in `.kiro/settings/` by a deterministic markdown parser (`parse_steering.py`). The JSON data files are checked into the repo and regenerated via hook when steering files change.

**Auto-generated (deterministic parser):**
- `approved_actions.json` ← `project-rules.md`
- `sla_table.json` ← `vulnerability-management-standards.md`
- `classification_rules.json` ← `data-protection-standards.md`
- `security_checklists.json` ← `security-monitoring-standards.md`
- `lob_alignment.json` ← `technology-placement-steering-standards.md`

**Manual review (hand-authored, declarative references):**
- `placement_rules.json` ← `technology-placement-steering-standards.md` (8-step decision tree)
- `classification_logic.json` ← `data-protection-standards.md` (conditional classification)

## Steering Files (still loaded for context)

The tools accelerate lookups but the full steering files remain available for edge cases, exception processes, and principles:
- `technology-placement-steering-standards.md` — full placement process narrative
- `project-rules.md` — implementation pitfalls and coding rules
- `vulnerability-management-standards.md` — scanning, patching, supply chain
- `data-protection-standards.md` — key management, DLP, lifecycle
- `security-monitoring-standards.md` — SIEM, alerting, Zscaler, BeyondTrust
