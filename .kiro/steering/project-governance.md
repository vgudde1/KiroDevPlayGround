---
inclusion: always
---

# Project Governance

This project is governed by enterprise steering standards. These rules apply to all code generation, design work, and feature specifications.

## Core Standards (always apply)

#[[file:.kiro/settings/project-rules.md]]
#[[file:.kiro/settings/technical-steering-standards.md]]
#[[file:.kiro/settings/data-protection-standards.md]]

## Skills — Follow When Relevant

When asked to design a solution, create architecture, or run a design phase, follow the design-phase skill. It defines 12 mandatory deliverables with gates:

#[[file:.kiro/skills/design-phase/SKILL.md]]

When a spec's design.md is complete and governance documents are needed, or after vibing changes into design.md, follow the design-governance-sync skill:

#[[file:.kiro/skills/design-governance-sync/SKILL.md]]

When building or implementing features (full-stack or otherwise), follow the build-order skill. It enforces data contract first, then pipeline, then infrastructure, then backend, then frontend:

#[[file:.kiro/skills/build-order/SKILL.md]]

When reviewing security before deployment, PR merge, or release, follow the security-review skill:

#[[file:.kiro/skills/security-review/SKILL.md]]

## Requirements

System-level requirements and constraints are in `docs/requirements/`. Any feature specs created in `.kiro/specs/` must not contradict approved requirements or the NFRs defined in `project-config.yaml`.

## Additional Standards (Loaded On-Demand by Powers)

Platform-specific and domain-specific standards are loaded selectively by powers when those topics arise:

- **AWS work** → `aws-governance` power loads `project-rules-aws.md` (Lambda, DynamoDB, S3, Cognito, API Gateway, Inspector)
- **Azure work** → `azure-governance` power loads `project-rules-azure.md` (Functions, Entra ID, Logic Apps, Web Apps, Storage)
- **AI/agentic work** → `design-governance` power loads `project-rules-ai.md` (LLM prompting, AgentCore, MCP, guardrails, agentic patterns)
- **Security/monitoring** → `security-ops` power loads security monitoring, incident response, vulnerability management standards
- **Placement decisions** → `enterprise-governance` power provides hosting decision tools

You do not need to load these manually — they activate based on conversation context.
