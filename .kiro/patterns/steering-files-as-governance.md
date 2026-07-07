# Steering Files as Governance: ELI5

## The Problem

You run a driving school. You write a 200-page Highway Code. You hand it to every new driver. You make them sign a form saying they've read it. Six months later, half of them are running red lights and parking on pavements.

"But it's in the Code!" you say. "Page 47, section 3.2.1!"

Nobody memorises a 200-page document. Especially not at the moment they're making a decision — turning the wheel, choosing a lane, deciding when to brake. The rules need to be **in the car**, not in a book on a shelf at home.

## The Solution: Rumble Strips, Lane Markings, and Guardrails on the Road Itself

Instead of relying on drivers to memorise the Code, you embed the rules **into the road**:

- **Lane markings** — you can't accidentally drift if the lines are right there
- **Rumble strips** — you feel the vibration before you've gone off-road
- **Speed bumps** — you physically can't go too fast in a residential area
- **Crash barriers** — even if you lose control, you can't go over the cliff

The driver doesn't need to remember "section 3.2.1 says don't cross a solid white line." The solid white line is painted on the road in front of them. They see it in real time, at the moment of decision.

That's what **steering files** do for development. Instead of standards on a wiki that nobody reads at the moment of writing code, you put **small, specific rule files directly in the project** — where the AI assistant reads them automatically before every response.

## The Pieces of the Road

### The Painted Lines (.kiro/settings/)

A folder of short markdown files inside every project. The AI reads them at the start of every session — like a driver seeing the road markings before they start driving:

```
your-project/
├── .kiro/
│   └── settings/          ← The AI reads these before every response
│       ├── security.md        (lane markings for auth, encryption, secrets)
│       ├── architecture.md    (lane markings for service design, patterns)
│       ├── testing.md         (lane markings for coverage, test types)
│       ├── data-handling.md   (lane markings for PII, retention, classification)
│       └── ...
├── src/
└── README.md
```

Each file is short (50-150 lines), focused on one topic, and written as direct rules — not essays, not justifications, just "do this, don't do that."

### What a Painted Line Looks Like

```markdown
# Security Lane Markings

## Authentication
- All API endpoints require authentication (no exceptions unless explicitly flagged public)
- Never store tokens in the browser's localStorage
- Session timeout: 30 minutes idle, 8 hours absolute

## Encryption
- All data at rest must be encrypted
- Sensitive data uses customer-managed encryption keys
- All data in transit uses TLS 1.2+

## Input Validation
- Validate ALL user input at the API boundary
- Use parameterised queries — never string concatenation
- Reject unknown fields (allowlist, not blocklist)
```

Short. Imperative. No preamble. The AI reads this and follows it — like a driver following lane markings without needing to recall why they're there.

### The Road Builder's Template (Distribution)

The painted lines don't start from scratch on every road. They come from a **master template** — a standard road design maintained by the highways authority (platform team):

```
MasterRoadDesign/                   ← Template (platform team maintains)
├── .kiro/
│   └── settings/
│       ├── security.md             ← 14 standard lane markings
│       ├── architecture.md
│       ├── testing.md
│       ├── ...
│       └── compliance.md
├── crash-barriers/
│   ├── aws-security-baseline/      ← Pre-built guardrails (Terraform modules)
│   └── azure-security-baseline/
├── speed-cameras/
│   └── workflows/                  ← Automated enforcement (CI scans)
└── init-road.py                    ← "Open this road for traffic" script
```

When a new road (project) is built:
1. Start from the master template
2. Run `init-road.py` — road is now open for traffic
3. All lane markings are already painted from day 1
4. Every driver (AI session) follows them automatically

### The Local Adjustments (Project Config)

Not every road has the same speed limit. Some roads pass through school zones (stricter rules). Some are motorways (different constraints). A configuration file parameterises the rules:

```yaml
# project-config.yaml — this specific road's characteristics

road:
  name: "Affordability Portal"
  speed_zone: "production"      # stricter than 'development'
  region: "uk-south"

restrictions:
  pci_dss: false                # no card data on this road
  gdpr: true                    # GDPR lane markings apply

authorities:
  highway_patrol: "@org/security-team"
  road_inspector: "@org/architecture-team"
```

The lane markings reference this config: "If `restrictions.pci_dss` is true, apply additional card-data handling markings."

---

## How It Works In Practice

### Before (Rules on the Wiki)

```
Driver: "I need to turn right here"
Navigator (AI): *turns right across a solid white line, into oncoming traffic*
Driver: *ships it because it compiles*
Highway Patrol: *finds the wreck 3 months later in a pen test*
```

### After (Rules on the Road)

```
Driver: "I need to turn right here"
Navigator (AI): *sees the solid white line painted on the road*
Navigator (AI): *takes the next junction instead, merges safely*
Driver: *ships it — already compliant*
```

The driver didn't memorise the Code. They didn't check the wiki. The AI followed the markings because they were right there on the road surface.

---

## The Road Hierarchy

Lane markings work at multiple levels:

```
┌─────────────────────────────────────────────────┐
│  The Highway Code (wiki, PDF, org policies)     │  ← Source of truth
└─────────────────────────┬───────────────────────┘
                          │ Extracted into road markings
                          ▼
┌─────────────────────────────────────────────────┐
│  Master Road Template (.kiro/settings/)         │  ← Platform team paints
└─────────────────────────┬───────────────────────┘
                          │ Stamped onto every new road
                          ▼
┌─────────────────────────────────────────────────┐
│  This Road (.kiro/settings/)                    │  ← Lives with the project
└─────────────────────────┬───────────────────────┘
                          │ AI reads at every session
                          ▼
┌─────────────────────────────────────────────────┐
│  Safe Driving (compliant code output)           │  ← Result
└─────────────────────────────────────────────────┘
```

### Who Paints What

| Layer | Who | How Often |
|-------|-----|-----------|
| The Highway Code | Security / Architecture authorities | Quarterly |
| Master template | Platform team (extracts from the Code) | Monthly |
| This road's markings | Project team (can adjust locally) | As needed |

### Can a Road Override the Template?

Yes — but visibly. A project can repaint a line, but:
- The change is in version control (visible to inspectors)
- CODEOWNERS requires platform team sign-off on `.kiro/settings/` changes
- CI can compare against the master template and flag any deviations

---

## The Three Layers of Road Safety

The template provides more than just painted lines:

### 1. Lane Markings (Steering Files)

Rules the AI follows during development. Preventive — stops bad code from being written in the first place.

### 2. Crash Barriers (Security Baseline Modules)

Pre-built infrastructure guardrails. One command enables all mandatory security services (monitoring, threat detection, compliance scanning). Even if the driver ignores the lane markings, the crash barriers prevent catastrophic outcomes.

### 3. Speed Cameras (CI Workflows)

Automated enforcement that catches violations after the fact. Code scanning, dependency checks, secret detection. Reusable across all roads — update the camera once, every road gets the improvement.

Together: **prevention (markings) + protection (barriers) + detection (cameras).**

---

## When Road Markings Don't Help

- **Dirt track** — a personal project or throwaway prototype doesn't need lane markings. The overhead exceeds the benefit.
- **The driver already knows** — if you have one experienced driver on a short familiar road, the markings add friction without preventing anything they wouldn't already avoid.
- **Markings change daily** — if your standards are still forming, painting lines that get repainted every week creates confusion. Stabilise first, then paint.
- **No navigator in the car** — steering files are read by AI assistants. Without AI in the workflow, the files are still useful documentation, but the automatic enforcement disappears.
- **Markings aren't the whole safety system** — you still need crash barriers (infrastructure guardrails), speed cameras (CI scanning), and road inspections (architecture reviews). Painted lines alone don't prevent all accidents.

## Common Mistakes

| Mistake | What Happens | Fix |
|---------|-------------|-----|
| Painting a novel on the road (500+ line files) | AI context fills up, rules get diluted | 50-150 lines per file. Split by topic. |
| Vague markings ("drive safely") | AI can't act on vague guidance | Specific: "All endpoints require JWT auth" |
| Template never repainted | New rules from the Code never reach the roads | Monthly sync from Code → template |
| No CODEOWNERS on `.kiro/` | Anyone can erase the lines silently | Require platform team review for changes |
| Contradictory markings | AI follows whichever it reads last | One owner per topic, cross-review |
| Only relying on markings | Ignoring barriers and cameras | Defence in depth: prevent + protect + detect |

## Summary

> Paint the rules on the road, not in a book at home. Short, specific, visible at the moment of decision. Distribute via a master template. Let the AI follow them automatically. Audit changes in version control. Update once, propagate everywhere.

---

## Appendix A: Steering File Pseudocode

### Architecture Overview

```mermaid
graph TB
    subgraph Code["The Highway Code (Org Standards)"]
        Policies[Security Policies<br/>Architecture Standards<br/>Compliance Requirements]
    end

    subgraph Template["Master Road Template"]
        Settings[.kiro/settings/<br/>14 steering files]
        Modules[crash-barriers/<br/>Terraform security modules]
        Workflows[speed-cameras/<br/>CI/CD workflows]
        Init[init-road.py<br/>New project setup]
    end

    subgraph Project["This Road (Project Repo)"]
        ProjSettings[.kiro/settings/<br/>Inherited + local adjustments]
        Config[project-config.yaml<br/>Road-specific parameters]
        Source[src/<br/>Application code]
    end

    subgraph AI["Navigator (AI Assistant)"]
        Read[Reads settings at session start]
        Generate[Generates compliant code]
    end

    Policies -->|"Extracted monthly"| Settings
    Template -->|"Stamped on new projects"| Project
    ProjSettings --> Read
    Config --> Read
    Read --> Generate
    Generate --> Source
```

### The Template Distribution Flow

```mermaid
sequenceDiagram
    participant PT as Platform Team
    participant Template as Master Template (GitHub)
    participant Dev as Developer
    participant Repo as New Project Repo
    participant AI as AI Assistant

    PT->>Template: Update steering files (monthly)
    Dev->>Template: Create new repo from template
    Template-->>Repo: All settings, modules, workflows copied
    Dev->>Repo: Run init-road.py (configure project-specific values)
    
    loop Every AI session
        AI->>Repo: Read .kiro/settings/ (all files)
        AI->>Repo: Read project-config.yaml
        Dev->>AI: "Add a user registration endpoint"
        AI-->>Dev: Code that follows all lane markings automatically
    end
```

### Steering File Examples

```typescript
// What a steering file looks like when parsed by the AI

/*
 * File: .kiro/settings/security.md
 * 
 * # Security Lane Markings
 * 
 * ## Authentication
 * - All API endpoints require authentication (Cognito JWT or API key)
 * - Never store tokens in localStorage — use httpOnly cookies or in-memory
 * - Session timeout: 30 minutes idle, 8 hours absolute
 * - Token validation: check signature, expiry, issuer, audience
 * - Never trust client-supplied identity — decode from verified token
 * 
 * ## Secrets
 * - All secrets in managed secret stores (Secrets Manager, SSM SecureString)
 * - Never: hardcode, commit, log, or include in error messages
 * - Reference by name: getSecret('db-connection'), never by value
 * - Rotate every 90 days (automated where possible)
 * 
 * ## Data Protection
 * - Sensitive fields: encrypted with customer-managed key (CMK)
 * - Standard fields: encrypted with provider-managed keys (default)
 * - PII: identified in data contract with retention period
 * - Right to deletion: soft-delete with 30-day purge window
 */
```

### The CODEOWNERS Gate

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant PT as Platform Team
    participant CI as CI Pipeline

    Dev->>GH: PR modifies .kiro/settings/security.md
    GH->>PT: Auto-request review (CODEOWNERS rule)
    GH->>CI: Run drift detection
    CI->>CI: Compare against master template
    
    alt Strengthening the rule
        PT-->>GH: Approved ✓
    else Weakening the rule
        PT-->>GH: "Why are you relaxing this? Please justify."
    else Drift from template
        CI-->>GH: "⚠️ This file differs from the master template"
    end
```

```yaml
# .github/CODEOWNERS — protect the lane markings

# Platform team must approve any changes to steering files
.kiro/settings/  @org/platform-team

# Security team must approve security-specific changes
.kiro/settings/security.md  @org/security-team @org/platform-team
```

### The Three-Layer Safety Model

```mermaid
graph TB
    subgraph Prevention["Layer 1: Prevention (Lane Markings)"]
        S1[security.md]
        S2[architecture.md]
        S3[testing.md]
        S4[data-handling.md]
    end

    subgraph Protection["Layer 2: Protection (Crash Barriers)"]
        M1[GuardDuty]
        M2[Security Hub]
        M3[AWS Config Rules]
        M4[WAF]
    end

    subgraph Detection["Layer 3: Detection (Speed Cameras)"]
        W1[CodeQL SAST]
        W2[Dependency scanning]
        W3[Secret detection]
        W4[DAST]
    end

    subgraph Timeline["When They Act"]
        T1[Dev time<br/>Before code exists]
        T2[Deploy time<br/>Infrastructure guardrails]
        T3[CI/CD time<br/>After code is written]
    end

    Prevention --> T1
    Protection --> T2
    Detection --> T3
```

```hcl
# crash-barriers/main.tf — one command enables all mandatory security services

module "security_baseline" {
  source = "github.com/org/MasterTemplate//crash-barriers/aws-security-baseline"

  project_name = var.project_name
  environment  = var.environment
  alert_email  = var.security_email
}

# This enables: GuardDuty, Security Hub, AWS Config, CloudTrail,
# Inspector, Macie, Budget alerts — all with org-standard configuration.
# The driver can't remove the crash barriers without platform team approval.
```
