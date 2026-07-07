# Governance Architecture: Steering, Skills, Powers, Hooks & Patterns

**Version:** 1.1  
**Last Updated:** June 28, 2026  
**Owner:** Platform Team

---

## Overview

SecureByDesign uses five complementary mechanisms to guide and enforce development standards. Each operates at a different level of automation:

```
Steering          Skills              Powers              Hooks               Patterns
──────────────────────────────────────────────────────────────────────────────────────────►
"You should"      "Follow these       "The tool           "This happens       "Consider this
                   steps"              returns X"          automatically"       approach"

Passive context   Active runbook      Deterministic       Automatic trigger   Advisory reference
Agent interprets  Agent follows       Code enforces       System enforces     Agent/human reads
Portable (any AI) Kiro-specific       Kiro-specific       Kiro-specific       Portable (any AI)
```

---

## How Each Mechanism Works

### Steering Files (`.kiro/settings/`)

**What:** 14 markdown documents containing organisational standards — principles, rules, tables, processes.

**When used:** Loaded into the agent's context window. Powers activate relevant subsets based on conversation keywords rather than loading all 14 files every time.

**Portability:** These files work with any AI tool that reads markdown (Cursor, Windsurf, Copilot, etc.). They are the single source of truth for all governance standards.

**Key property:** Complete and self-contained. A human or any AI tool can read these files and understand the full standard without needing the Power tools.

### Skills (`.kiro/skills/`)

**What:** Step-by-step workflows with explicit gates that enforce sequence.

**When used:** Invoked explicitly by the user or agent for multi-step processes.

**Available skills:**
- `design-phase` — generates 12 design deliverables in order
- `build-order` — enforces 7-phase build sequence with gates
- `new-project` — bootstraps from template with CI/CD validation
- `security-review` — pre-deployment security checklist
- `compliance-assessment` — assess project against updated steering, produce impact assessment for ARB

**Key property:** Skills enforce *process* (what order, what gates). They don't provide data or make decisions — they drive workflows.

### Powers (`.kiro/powers/`)

**What:** Two types working together:

1. **Enterprise Governance Power** — an MCP server providing 5 deterministic tools that return structured, consistent answers for governance lookups and decisions
2. **Context Powers** — lightweight Powers that Kiro activates automatically based on keywords in your conversation, loading only the relevant steering files into context (you don't choose — Kiro detects what you're working on)

**When used:** Activated automatically by Kiro based on conversation keywords. The MCP tools are called by the agent when it needs a precise answer.

**Available tools:**

| Tool | What it does |
|---|---|
| `validate_github_action` | Checks if an action is approved, returns correct SHA |
| `get_vulnerability_sla` | Returns SLA, pipeline behaviour, escalation for a CVSS score |
| `classify_field` | Classifies a data field, returns encryption/isolation requirements |
| `get_security_requirements` | Returns mandatory services and per-resource checklists |
| `get_placement_recommendation` | Returns hosting recommendation with LOB/gravity analysis |

**Context Powers (Kiro activates these automatically — no developer action):**

| Power | Kiro activates when you mention... | Loads steering for |
|---|---|---|
| `aws-governance` | AWS keywords | Placement, project-rules, security-monitoring, data-protection |
| `azure-governance` | Azure keywords | Placement, project-rules-azure, security-monitoring, data-protection |
| `design-governance` | Design/architecture keywords | Design-phase-automation, architecture-docs, AI/ML security |
| `security-ops` | Vulnerability/incident keywords | Vulnerability-mgmt, incident-response, secure-pipeline, security-governance |

**Key property:** Powers provide *deterministic answers* (same input → same output) and *context efficiency* (only relevant steering loaded).

### Hooks (`.kiro/hooks/`)

**What:** Event-driven triggers that fire automatically on IDE events.

**When used:** Without human intervention — fires on file save, file create, or task completion.

**Available hooks:**

| Hook | Fires on | Action |
|---|---|---|
| `regenerate-power-data` | Any `.kiro/settings/*.md` edit | Runs parser to regenerate JSON data files |
| `classify-new-fields` | Model/schema file edits | Asks agent to classify new fields |
| `validate-workflow-actions` | Workflow file edits | Asks agent to verify action SHAs |
| `placement-check` | New Terraform files | Asks agent to verify provider alignment |

**Key property:** Hooks enforce *automatically* — the developer doesn't need to remember to check.

---

### Patterns (`.kiro/patterns/`)

**What:** Advisory architecture guides explaining when and how to apply specific patterns (e.g. single-table DynamoDB, immutable records, data contracts, ReAct agents).

**When used:** Referenced during design and build phases. Skills prompt the agent to check patterns. Architects can also ask directly.

**Key property:** Patterns are **advisory, not mandatory**. They are pull-based (architect asks or skill prompts) rather than push-based (system suggests). No automation triggers on pattern files — just drop a markdown file in the directory.

**How they surface:**

| Context | Mechanism |
|---|---|
| Design phase | Skill says "check `.kiro/patterns/`" → architect reads or asks Kiro |
| Build phase | Skill says "check `.kiro/patterns/`" → architect reads or asks Kiro |
| ArchAssessor | Patterns sync to KB bucket → assessor checks if ADD aligns |
| Vibe coding | Architect asks "is there a pattern for X?" → Kiro reads the file |

**Adding a new pattern:** Create a markdown file in `.kiro/patterns/`. No config update needed. Deploy scripts sync the directory to the standards KB bucket automatically.

**Distinction from steering:** Steering files (`.kiro/settings/`) are **mandatory** — violations are flagged. Patterns are **recommended** — they guide good decisions but aren't enforced.

See [ADR: Patterns as Reference Content](../decisions/ADR-patterns-as-reference-content.md) for the full rationale.

---

## How They Work Together

```
Developer saves a steering file
    │
    ├── Hook fires → deterministic parser regenerates JSON
    │                 (Power tools now serve updated data)
    │
Developer starts building an Azure project
    │
    ├── azure-governance Power activates (keyword match)
    │   └── Loads only Azure-relevant steering into context
    │
    ├── Developer asks "where should I host this?"
    │   └── Agent calls get_placement_recommendation tool
    │       └── Returns structured answer with LOB + gravity analysis
    │
    ├── Developer creates a data model
    │   └── classify-new-fields hook fires
    │       └── Agent calls classify_field for each new field
    │
    ├── Developer invokes build-order skill
    │   └── Skill enforces: Data Contract → CI/CD → Infra → Backend → Frontend
    │       └── At CI/CD phase, agent calls validate_github_action for each action
    │
    └── Developer edits a workflow file
        └── validate-workflow-actions hook fires
            └── Agent verifies all SHAs are correct
```

---

## Architecture Decisions

### Why steering files remain complete

The steering files are **not** slimmed down when Power tools are added. Tables, decision processes, and checklists remain in the markdown. This ensures:

1. **Portability** — files work with any AI tool, not just Kiro
2. **Human readability** — auditors, new joiners, and compliance teams can read the standards directly
3. **Fallback** — if the Power MCP server isn't running, the agent can still read the steering
4. **Auditability** — the standards are visible in the repo without running code

### Why Power tools exist alongside steering

For high-precision lookups (SHAs, SLAs, classification rules), agent interpretation of markdown tables is unreliable — it may hallucinate values or skip steps. The Power tools provide:

1. **Determinism** — same input always produces same output
2. **Speed** — tool call returns instantly vs agent parsing 500-line documents
3. **Enforcement** — required parameters can't be skipped
4. **Consistency** — every developer gets the same answer

### Why JSON is generated from markdown (not the reverse)

The markdown is the human-maintained source of truth. A deterministic parser extracts structured tables into JSON that the MCP server consumes. This means:

1. **Humans edit markdown** — readable, reviewable, familiar
2. **Machines read JSON** — fast, typed, reliable
3. **Hook keeps them in sync** — fires on every steering file save
4. **CI validates** — fails if markdown and JSON diverge

---

## Maintenance Guide for Steering Authors

### When you update a steering file

1. **Edit the markdown** in `.kiro/settings/` as normal
2. **The hook fires automatically** — `regenerate-power-data` runs the parser and updates JSON
3. **Verify the output** — check the JSON diff makes sense (it will appear in your git status)
4. **Commit both** — the markdown change AND the regenerated JSON in the same commit
5. **Update version/date** — per the Document Versioning rules in `project-rules.md`

### What triggers automatic regeneration

The parser extracts these tables automatically:

| Steering file | Table heading | Output JSON |
|---|---|---|
| `project-rules.md` | "GitHub Actions — Approved Versions" | `approved_actions.json` |
| `vulnerability-management-standards.md` | "By Severity" | `sla_table.json` |
| `data-protection-standards.md` | "Classification Levels" + "At Rest" | `classification_rules.json` |
| `security-monitoring-standards.md` | "Every AWS Account Must Have" + "Every Azure Subscription Must Have" + "Alert Routing" | `security_checklists.json` |
| `technology-placement-steering-standards.md` | "Managed Segregation" (LOB table) | `lob_alignment.json` |

**If you change these tables**, the JSON regenerates automatically. No manual action needed beyond committing the result.

### What requires manual JSON update

Two files contain complex decision logic that can't be reliably extracted from prose:

| JSON file | When to update | What to check |
|---|---|---|
| `placement_rules.json` | When the 8-step placement process logic changes (new steps, changed thresholds, new decision rules) | Gate definitions, cost thresholds, location tiers, known systems |
| `classification_logic.json` | When classification rules change (new levels, new PII indicators, changed isolation requirements) | Rule priority order, indicator lists, post-classification mappings |

**You do NOT need to update these for:**
- Wording/clarification changes to the narrative
- Adding examples or rationale text
- Formatting changes

**You DO need to update these for:**
- Adding a new classification level
- Changing which PII indicators trigger Customer Sensitive
- Adding a new step to the placement process
- Changing the cost governance thresholds
- Adding/removing a known system from the data gravity table

### Adding a new approved GitHub Action

1. Add the row to the table in `project-rules.md` (Action | Version | Commit SHA)
2. Save the file — hook regenerates `approved_actions.json`
3. Verify: `python3 .kiro/powers/enterprise-governance/server/parse_steering.py`
4. Commit both files

### Changing a vulnerability SLA

1. Edit the "By Severity" table in `vulnerability-management-standards.md`
2. Save — hook regenerates `sla_table.json`
3. Update the golden test if the expected values changed: `server/data/tests/golden_tests.json`
4. Commit all three files

### Adding a new mandatory security service

1. Add to the relevant table ("Every AWS Account Must Have" or "Every Azure Subscription Must Have") in `security-monitoring-standards.md`
2. Save — hook regenerates `security_checklists.json`
3. Commit both files
4. Update the Terraform security-baseline module to deploy the new service

### Adding a new LOB or changing provider alignment

1. Edit the LOB table under "Managed Segregation" in `technology-placement-steering-standards.md`
2. Save — hook regenerates `lob_alignment.json`
3. **Also update** `placement_rules.json` if the new LOB needs specific data gravity entries
4. Commit all changed files

### Running the parser manually

```bash
cd ~/KiroBookOfGuidance
python3 .kiro/powers/enterprise-governance/server/parse_steering.py
```

Output shows OK/ERROR/WARN for each extraction. Exit code 0 = all good, 1 = failures.

### Verifying golden tests

Golden tests are in `server/data/tests/golden_tests.json`. After any data change, verify the tools still return expected results. A formal test runner can be added — for now, the tests document expected behaviour and can be validated manually or via CI.

---

## Control Traceability: Design Claims → Implementation Evidence

### The Problem

The steering files ensure that design documents (ADDs) reference specific control IDs from `docs/compliance/control-standard-mapping.csv` (e.g., "This solution satisfies DAT-001, IAM-003, NET-003"). The existing `validate_controls.py` CI script checks that controls with Terraform/pipeline evidence exist *somewhere* in the repo. But there is no closed loop that traces a *specific project's ADD claims* to *that project's actual implementation*.

A project could claim DAT-001 (CMK encryption) in its ADD but never actually deploy a customer-managed key — and nothing would catch it until a manual security review.

### The Solution: Extended CI Validation + Hook

This is an **automated test** (not a Power tool) because the answer depends on the current repo state, not on a fixed data lookup. The right mechanisms are:

1. **Extended `validate_controls.py`** — parse the project's ADD, extract claimed control IDs, look up expected evidence per control from the CSV, verify that evidence exists in the repo
2. **Hook trigger** — fires after design phase completion or infrastructure build to run the validation early
3. **Build-order skill gate** — the gate after the infrastructure phase requires this check to pass before proceeding

### Why This Is Not a Power Tool

| Characteristic | Power tool | Automated test |
|---|---|---|
| Input | Structured parameters | Current repo state |
| Output | Deterministic (same input → same answer) | Stateful (depends on what's been built) |
| Example | "What's the SLA for CVSS 8.5?" → always "7 days" | "Does this repo implement DAT-001?" → depends on repo |

The control traceability check scans files, parses documents, and reports pass/fail based on what exists. That's a test, triggered by a hook, validated in CI.

### Implementation

**Hook (fires after design or infrastructure changes):**

```json
{
  "enabled": true,
  "name": "Validate ADD control claims",
  "description": "After design or infrastructure changes, verify claimed controls have implementation evidence",
  "version": "1.0.0",
  "when": {
    "type": "fileEdited",
    "patterns": ["docs/design/**/*.md", "infrastructure/**/*.tf", "modules/**/*.tf"]
  },
  "then": {
    "type": "askAgent",
    "prompt": "A design document or infrastructure file was modified. Run validate_controls.py to check that all control IDs claimed in the ADD have corresponding implementation evidence in the repo. Report any controls that are claimed but not evidenced."
  }
}
```

**CI step (backstop in pipeline):**

The existing `validate_controls.py` is extended to:
1. Find the project's ADD (e.g., `docs/design/ADD-*.md`)
2. Extract control IDs referenced in Section 4 (Security)
3. For each claimed control, look up the expected evidence in `control-standard-mapping.csv`
4. Verify the evidence exists (Terraform resource defined, pipeline gate present, etc.)
5. Fail the build if claimed controls lack evidence

**Build-order skill integration:**

The `build-order` skill's infrastructure phase gate should include: "Run `validate_controls.py --trace-add` and confirm all claimed controls have evidence before proceeding to backend."

---

## File Map

```
.kiro/
├── settings/                           # SOURCE OF TRUTH — 14 steering files (portable markdown)
│   ├── technical-steering-standards.md
│   ├── technology-placement-steering-standards.md
│   ├── project-rules.md
│   ├── project-rules-azure.md
│   ├── data-protection-standards.md
│   ├── security-monitoring-standards.md
│   ├── vulnerability-management-standards.md
│   ├── secure-pipeline-standards.md
│   ├── security-governance-standards.md
│   ├── incident-response-standards.md
│   ├── design-phase-automation.md
│   ├── full-stack-build-order-standards.md
│   ├── architecture-documentation-standards.md
│   └── ai-ml-security-standards.md
├── skills/                             # PROCESS ENFORCEMENT — sequential workflows with gates
│   ├── build-order/SKILL.md
│   ├── design-phase/SKILL.md
│   ├── new-project/SKILL.md
│   ├── security-review/SKILL.md
│   └── compliance-assessment/SKILL.md
├── powers/                             # TOOLS + CONTEXT LOADING
│   ├── enterprise-governance/          # MCP server with 5 deterministic tools
│   │   ├── POWER.md
│   │   ├── mcp.json
│   │   └── server/
│   │       ├── main.py                 # FastMCP server
│   │       ├── parse_steering.py       # Deterministic markdown parser
│   │       ├── pyproject.toml
│   │       └── data/
│   │           ├── manifest.json       # Declares auto vs manual tiers
│   │           ├── approved_actions.json     # ← auto-generated
│   │           ├── sla_table.json            # ← auto-generated
│   │           ├── classification_rules.json # ← auto-generated
│   │           ├── security_checklists.json  # ← auto-generated
│   │           ├── lob_alignment.json        # ← auto-generated
│   │           ├── placement_rules.json      # ← manual review
│   │           ├── classification_logic.json # ← manual review
│   │           └── tests/
│   │               └── golden_tests.json
│   ├── aws-governance/POWER.md         # Selective loader
│   ├── azure-governance/POWER.md       # Selective loader
│   ├── design-governance/POWER.md      # Selective loader
│   └── security-ops/POWER.md           # Selective loader
├── hooks/                              # AUTOMATIC TRIGGERS
│   ├── regenerate-power-data.kiro.hook
│   ├── classify-new-fields.kiro.hook
│   ├── validate-workflow-actions.kiro.hook
│   └── placement-check.kiro.hook
├── patterns/                           # ADVISORY REFERENCE — architecture pattern guides
│   ├── README.md
│   ├── single-table-dynamodb.md
│   ├── immutable-records-and-correction-workflows.md
│   ├── react-agents-and-fan-out.md
│   ├── data-contracts.md
│   └── steering-files-as-governance.md
└── agents/
    └── BookOfG.json                    # Agent persona
```

---

**Document Version:** 1.1  
**Last Updated:** June 28, 2026
