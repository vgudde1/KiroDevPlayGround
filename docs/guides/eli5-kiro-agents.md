# How Kiro Agents Work — ELI5

**Audience:** Anyone who wants to understand what Kiro agents are, why we use them, and how they fit into our governance  
**Date:** 19 June 2026

---

## The Big Picture (30-Second Version)

Think of agents like job roles you give to the AI. Without an agent, the AI is a generalist — smart but unguided. With an agent, it becomes a specialist that knows your rules, has the right tools, and refuses to do things outside its remit.

```
You (developer/platform engineer)
        ↓
   Kiro Agent
   (role + rules + tools)
        ↓
  ┌─────┼─────────┐
  ↓     ↓         ↓
Skills  Hooks    Steering Files
(what   (auto-   (the rules
 it can  checks)  it follows)
 do)
        ↓
  Governed AI Output
  (code, docs, reviews)
```

An agent = a JSON file that says: "You are X. You can use Y tools. You always read Z files. Before/after you do things, run these checks."

---

## What Problem Do They Solve?

| Without Agents | With Agents |
|---|---|
| AI doesn't know your standards exist | Standards are loaded into every conversation automatically |
| Developer must remember to follow the design phase | Agent refuses to write code until design docs are done |
| Security rules are passive documents | Security rules are active guardrails the AI enforces |
| Every developer gets a different AI experience | Every developer gets the same governed experience |
| You hope people read the steering files | The AI reads them for every single prompt |
| Reviews happen after the work is done | Checks happen during the work, in real time |

---

## The Five Parts of an Agent

### 1. Prompt — "Who are you?"

A system instruction that tells the AI its role, personality, and boundaries.

**Example:** "You are a security reviewer. You only assess code against our control standards. You never modify files."

### 2. Resources — "What do you know?"

Files loaded into the AI's context automatically. Two types:

- **`file://`** — Always loaded (steering files, data contracts, project config)
- **`skill://`** — Loaded on demand when relevant (design-phase, build-order, security-review)

**Our current BookOfG agent loads:**
```
file://.kiro/settings/*.md        ← All 14 steering standards
skill://.kiro/skills/**/SKILL.md  ← All skills, activated when needed
```

This means every conversation with this agent already knows all our rules.

### 3. Tools — "What can you do?"

Which capabilities the agent has access to:

| Tool | What It Does |
|------|--------------|
| `read` | Read files |
| `write` | Create/edit files |
| `shell` | Run terminal commands |
| `grep` | Search for text patterns |
| `glob` | Find files by name pattern |
| `code` | Code intelligence (search symbols, AST) |
| `use_aws` | Make AWS API calls |

You can also restrict tools:
- **`allowedTools`** — These run without asking permission
- **`toolsSettings`** — Fine-grained control (e.g. shell can only run `terraform plan`, never `rm -rf`)

**Why this matters:** A "reviewer" agent with only `read` and `grep` literally cannot break anything. A "deployer" agent with `shell` restricted to `terraform` commands can only do infra work.

### 4. Hooks — "What runs automatically?"

Commands that fire at specific moments without anyone asking:

| Trigger | When It Fires | Example Use |
|---------|---------------|-------------|
| `agentSpawn` | Agent starts up | Run `git status` to show current state |
| `userPromptSubmit` | You send a message | Inject today's date or ticket context |
| `preToolUse` | Before the AI uses a tool | Block writes to protected paths |
| `postToolUse` | After the AI uses a tool | Log what was changed |
| `stop` | AI finishes responding | Run `terraform fmt` or linting |

**The power:** A `preToolUse` hook can *block* an action by returning exit code 2. The AI is told why and must change approach. This is how you make rules unbypassable.

### 5. MCP Servers — "What external systems can you talk to?"

Integrations with external tools via the Model Context Protocol:

- Git server (commit history, diffs)
- GitHub (issues, PRs, reviews)
- Custom internal tools (governance APIs, control registries)

---

## When Do Agents Run?

Agents aren't background services. They run when you're talking to the AI:

```
┌─────────────────────────────────────────────────────────┐
│ You open a Kiro session (CLI or IDE)                     │
│                                                          │
│  1. Agent activates                                      │
│     → agentSpawn hooks fire                              │
│     → Resources (steering files) load into context       │
│                                                          │
│  2. You type a message                                   │
│     → userPromptSubmit hooks fire                        │
│     → AI reads your message + all loaded context         │
│                                                          │
│  3. AI decides to use a tool (e.g. write a file)         │
│     → preToolUse hooks fire (can block!)                 │
│     → Tool executes (if allowed)                         │
│     → postToolUse hooks fire                             │
│                                                          │
│  4. AI finishes its response                             │
│     → stop hooks fire (run linters, formatters, etc.)    │
│                                                          │
│  5. Repeat from step 2                                   │
└─────────────────────────────────────────────────────────┘
```

**Key insight:** The agent is active for the entire conversation. It's not a one-shot check — it governs every interaction.

---

## How They Fit Into Our Governance Stack

```
┌──────────────────────────────────────────────┐
│         Compliance Map (182 controls)          │
├──────────────────────────────────────────────┤
│       Steering Standards (14 documents)        │
├──────────────────────────────────────────────┤
│              Kiro Agent (BookOfG)              │  ← YOU ARE HERE
│  ┌─────────┐  ┌──────┐  ┌──────────────┐    │
│  │Resources│  │Skills│  │    Hooks      │    │
│  │(load    │  │(step │  │(block bad     │    │
│  │ rules)  │  │ by   │  │ actions in    │    │
│  │         │  │ step │  │ real time)    │    │
│  │         │  │guides│  │              │    │
│  └─────────┘  └──────┘  └──────────────┘    │
├──────────────────────────────────────────────┤
│        GitHub Actions (enforce in CI)          │
├──────────────────────────────────────────────┤
│       Cloud Controls (verify continuously)     │
└──────────────────────────────────────────────┘
```

The agent sits between "rules exist on paper" and "rules are enforced in CI." It catches issues **while the developer is working**, before code even gets committed.

---

## Objectives They Solve

| Objective | How the Agent Achieves It |
|-----------|---------------------------|
| Consistent security posture | Every session loads the same steering standards |
| Shift-left compliance | Issues caught during development, not in review |
| Reduced onboarding time | New developers get guided by the agent immediately |
| Design-before-code discipline | Agent refuses to implement until design phase deliverables exist |
| Correct build order | Agent follows data contract → infra → backend → frontend |
| No accidental damage | Tool restrictions prevent destructive operations |
| Audit trail | Hooks can log every tool invocation |
| Platform team scale | One agent config governs all downstream project repos |

---

## Multiple Agents for Different Jobs

You can have several agents and switch between them:

| Agent | Purpose | Tools | Loaded Standards |
|-------|---------|-------|------------------|
| `BookOfG` | General governed development | All | All steering + skills |
| `reviewer` | Security/architecture review | Read-only | Security + compliance |
| `deployer` | Terraform deployments | Shell (restricted) | Infra standards only |
| `onboarding` | Help new starters | Read-only | Developer guide + steering |

Switch with `/agent <name>` or `Shift+Tab`. Each agent sees different context and has different permissions.

---

## Where Do Agents Live?

| Location | Scope | Who Uses It |
|----------|-------|-------------|
| `.kiro/agents/` (in repo) | This project only | Anyone cloning this repo |
| `~/.kiro/agents/` (home dir) | All your projects | Just you, on your machine |

**For the platform team:** Agents in `KiroBookOfGuidance/.kiro/agents/` ship with the template. Every project created from this template inherits those agents automatically.

---

## Real-World Example Flow

**Scenario:** A developer asks Kiro to "build a user profile API"

```
1. Agent activates → loads 14 steering files + 7 skills

2. Developer: "Build a user profile API"

3. Agent checks: does docs/architecture/ADD-*.md exist?
   → No. Agent responds: "I need to run the design phase first.
     Let me generate the architecture documents."

4. Agent follows design-phase skill:
   → Produces ADD, STRIDE, DREAD, C4, data model, etc.
   → Hook checks all 12 deliverables exist

5. Developer approves design

6. Agent follows build-order skill:
   → Step 1: Data contract (field mapping, validation rules)
   → Step 2: Infrastructure (Terraform, KMS keys, DynamoDB)
   → Step 3: Backend (Lambda handlers, API Gateway routes)
   → Step 4: Frontend (if applicable)

7. At each step:
   → preToolUse hook validates writes match the data contract
   → stop hook runs checkov/linting after each response
   → Security standards are checked against every file created

8. Result: Governed, compliant, correctly-ordered implementation
```

---

## How to Create a New Agent

**Option A — Interactive:**
```
/agent create my-agent
```
Kiro asks you questions and generates the JSON.

**Option B — Manual:**
Create `.kiro/agents/my-agent.json`:
```json
{
  "name": "my-agent",
  "description": "What this agent does",
  "prompt": "You are a specialist in X. Follow Y rules.",
  "tools": ["read", "write", "shell"],
  "allowedTools": ["read"],
  "resources": [
    "file://.kiro/settings/project-rules.md",
    "skill://.kiro/skills/**/SKILL.md"
  ],
  "hooks": {
    "agentSpawn": [{ "command": "git status" }],
    "stop": [{ "command": "npm run lint" }]
  }
}
```

**Option C — From existing:**
```
/agent create new-agent --from BookOfG
```

---

## Real Problems We've Observed (And How Agents Fix Them)

These are patterns we've seen repeatedly during AI-assisted development. Each one is solvable with the right agent configuration.

### Problem 1: Insufficient Tests

**What we see:** The AI generates implementation code but creates minimal or no tests. Happy-path-only coverage. No edge cases. No error scenarios.

**Why it happens:** Without explicit instruction, the AI optimises for "get the feature working" — tests feel like a separate task it wasn't asked to do.

**How an agent fixes it:**

| Mechanism | What It Does |
|-----------|--------------|
| **Prompt** | Mandate: "Every function must have unit tests covering happy path, error cases, and edge cases. Never mark work complete without tests passing." |
| **`preToolUse` hook on `write`** | When a source file is being written, check whether a corresponding test file exists or is being created. Block (exit 2) if not. |
| **`stop` hook** | After each response, run the test suite. If coverage dropped or tests are missing, feed that back to the AI. |

```
Developer writes handler.ts
  → preToolUse fires: "No handler.test.ts found — blocked"
  → AI creates both files together
  → stop hook runs: npm test → all pass ✓
```

### Problem 2: Build Agent Escapes Security Guardrails

**What we see:** During implementation, the AI hits a problem (permissions error, missing resource, timeout). Instead of solving it within our standards, it reaches for the easy fix — wildcard IAM policies, disabling encryption, public S3 buckets, skipping VPC endpoints.

**Why it happens:** The AI is optimising for "make it work." Without guardrails loaded in context and enforced in real time, the path of least resistance often violates security standards.

**How an agent fixes it:**

| Mechanism | What It Does |
|-----------|--------------|
| **Resources** | Security steering files are always in context — the AI knows the rules before it starts |
| **`preToolUse` hook on `write`** | Scans file content for known anti-patterns (wildcard IAM, unencrypted resources, public access). Blocks with a message citing the specific steering standard violated. |
| **`toolsSettings.shell.deniedCommands`** | Blocks commands that bypass checks (`--no-verify`, `--skip-checks`) |
| **`toolsSettings.shell.allowedCommands`** | Restricts shell to known-safe commands (`terraform plan`, `checkov`, `npm test`) |

```
AI tries to write: "Effect": "Allow", "Action": "*"
  → preToolUse fires: "BLOCKED — violates project-rules.md §IAM:
     'No wildcard actions in IAM policies'. Use least-privilege."
  → AI rewrites with specific actions only
```

### Problem 3: Built Code Isn't Well Documented

**What we see:** The AI produces working code but skips inline comments, module docstrings, README updates, and API documentation. New team members can't understand what was built or why.

**Why it happens:** Documentation is invisible to "does it compile and pass tests?" — without explicit requirements, the AI treats it as optional.

**How an agent fixes it:**

| Mechanism | What It Does |
|-----------|--------------|
| **Prompt** | Mandate: "Every file must have a module-level comment. Every public function must have a docstring. When adding features, update the README and API docs." |
| **`stop` hook** | After each response, check that new files have documentation. Check that README was updated if new endpoints/modules were added. Feed gaps back to the AI. |
| **`postToolUse` hook on `write`** | After a file is written, verify it contains documentation (docstrings, comments, module headers). Warn if absent. |

```
AI creates new api/users.ts with no JSDoc
  → stop hook: "Documentation check failed:
     - api/users.ts: no module comment
     - getUserProfile(): no JSDoc
     - README.md: new /users endpoint not documented"
  → AI adds documentation in next turn
```

### Problem 4: Vibed Changes Aren't Synced Back to Design Documents

**What we see:** A developer "vibes" with the AI — iterating rapidly on code, adding fields, changing endpoints, refactoring flows. The implementation drifts from the spec's `design.md`, the data contract goes stale, the threat model doesn't reflect new attack surfaces, and the README describes something that no longer exists.

**Why it happens:** Vibing is fast and creative. Stopping to update six governance documents after every change kills the flow. So it doesn't happen — until review time, when everything is out of sync.

**How an agent fixes it:**

| Mechanism | What It Does |
|-----------|--------------|
| **`postToolUse` hook on `write`** | After source files are modified, detect whether changes contradict the data contract or design.md. Flag drift immediately. |
| **`design-governance-sync` skill** | Already exists in our repo. When triggered, it reads the current design.md, diffs against implementation, and updates all governance documents. Idempotent — safe to run repeatedly. |
| **Prompt** | Mandate: "After vibing changes that alter data models, endpoints, or architecture, run the design-governance-sync skill before marking work complete." |
| **`stop` hook** | At the end of a session, diff implementation against the data contract. If fields/endpoints exist in code but not in the contract, block completion. |

```
Developer vibes: "add a lastLogin field to the user profile"
  → AI adds field to DB schema, API response, and frontend
  → postToolUse fires: "WARNING — data-contract.md does not
     include 'lastLogin'. Design drift detected."
  → AI updates data contract, design.md entity table, and
     checks whether the new field needs classification/encryption
  → All documents stay in sync
```

### Putting It All Together

These four problems are solved by a single well-configured agent. The hooks catch issues in real time, the prompt sets expectations, and the resources ensure the AI always has the rules in context. The result:

```
Before agents:                          After agents:
─────────────────                       ─────────────────
Code → no tests → PR rejected          Code + tests created together
Code → IAM * → security review fails   Guardrail blocks → correct IAM written
Code → no docs → onboarding pain       Docs mandated at write time
Vibe → drift → stale design docs       Drift detected → auto-sync triggered
```

---

## Key Takeaways

1. **Agents are roles, not services** — they're active during your Kiro session, not running in the background
2. **Resources make rules automatic** — steering files load without anyone remembering to read them
3. **Skills give step-by-step guidance** — complex workflows (design phase, build order) happen in the right sequence
4. **Hooks enforce in real time** — bad actions get blocked before they happen
5. **Tool restrictions prevent accidents** — a reviewer literally cannot write files
6. **They ship with the template** — put agents in `.kiro/agents/` and every downstream project inherits them
7. **Multiple agents for multiple jobs** — switch context by switching agent, not by remembering different rules
