---
name: "security-ops"
displayName: "Security Operations (SecureByDesign)"
description: "Vulnerability management, incident response, secure pipelines, and security governance"
keywords: ["incident", "vulnerability", "CVE", "patch", "SLA", "pipeline", "SAST", "DAST", "SCA", "pen test", "SBOM", "dependabot", "trivy", "checkov", "gitleaks", "codeql"]
author: "Platform Team"
---

# Security Operations

Loads security operations steering when working on vulnerability management, incident response, or pipeline security.

## When to Load Steering Files
- Vulnerability triage or patching → `vulnerability-management-standards.md`
- Incident response procedures → `incident-response-standards.md`
- Pipeline security gates → `secure-pipeline-standards.md`
- Security governance and exceptions → `security-governance-standards.md`

## Available Tools (via enterprise-governance Power)
- `get_vulnerability_sla` — instant SLA lookup by CVSS score
- `validate_github_action` — verify action SHAs for pipeline hardening

## Related Skills
- `security-review` — pre-deployment security checklist
- `build-order` — Phase 2 enforces pipeline validation
