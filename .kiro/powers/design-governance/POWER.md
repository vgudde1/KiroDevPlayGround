---
name: "design-governance"
displayName: "Design Phase Governance (SecureByDesign)"
description: "Architecture design standards, threat modelling, design phase deliverables, and AI/ML runtime rules"
keywords: ["design", "architecture", "ADD", "architecture decisions", "threat model", "STRIDE", "DREAD", "C4", "deliverables", "design phase", "requirements", "ai", "llm", "bedrock", "openai", "agent", "agentic", "agentcore", "mcp", "guardrail", "rag", "orchestrator"]
author: "Platform Team"
---

# Design Governance

Loads design, architecture, and AI/ML steering when working on design phase deliverables, threat models, architecture decisions, or AI/agentic systems.

## Steering Files to Load

When this power activates, include these files in context:

- `design-phase-automation.md` — design document generation
- `architecture-documentation-standards.md` — ADD structure and content
- `ai-ml-security-standards.md` — AI/ML security controls and threat categories
- `project-rules-ai.md` — AI/ML runtime pitfalls (LLM prompting, AgentCore, MCP, guardrails, agentic patterns)
- `data-protection-standards.md` — data classification for ADD

#[[file:.kiro/settings/project-rules-ai.md]]

## Related Skills
- `design-phase` — enforces the 12-deliverable sequence with gates
- `security-review` — validates security posture before deployment
