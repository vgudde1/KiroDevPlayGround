---
name: "azure-governance"
displayName: "Azure Secure Build (SecureByDesign)"
description: "Azure-specific placement rules, project pitfalls, security baseline, and governance tools"
keywords: ["azure", "entra", "defender", "key vault", "function app", "app service", "aks", "cosmos db", "uksouth", "sentinel", "logic app", "azure openai", "front door", "container apps", "storage account", "managed identity"]
author: "Platform Team"
---

# Azure Governance

Loads Azure-specific steering and governance tools when working with Azure infrastructure or services.

## Steering Files to Load

When this power activates, include these files in context:

- `project-rules-azure.md` — Azure-specific pitfalls (Functions, Entra ID, Logic Apps, Web Apps, Storage)
- `technology-placement-steering-standards.md` — hosting/placement decisions
- `security-monitoring-standards.md` — security baseline and monitoring
- `data-protection-standards.md` — data classification and encryption

#[[file:.kiro/settings/project-rules-azure.md]]

## Available Tools (via enterprise-governance Power)
- `validate_github_action` — verify action SHAs in CI workflows
- `get_security_requirements(cloud_provider="azure")` — Azure mandatory services checklist
- `get_placement_recommendation` — hosting decision with LOB/gravity analysis
- `classify_field(cloud_provider="azure")` — classification with Azure encryption requirements
- `get_vulnerability_sla` — remediation timelines and pipeline gates
