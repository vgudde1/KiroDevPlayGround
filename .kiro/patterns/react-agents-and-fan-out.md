# ReAct Agents & Multi-Agent Fan-Out: ELI5

## The Problem

You own a detective agency. A client walks in and says: "Find out everything about this company's privacy practices." You hand the case to a junior detective. They sit at their desk, stare at the wall, and write a 10-page report from memory — half of it wrong, none of it sourced.

That's what happens when you give a single prompt to an LLM. It invents facts. It can't look things up. It can't decide to go back and check something. It just writes until it runs out of breath.

## The Solution: A Detective With a Desk, Tools, and a Timesheet

Instead of asking the detective to write from memory, you give them:

- A **case brief** pinned to their desk (what they're investigating, what success looks like)
- A **locked toolbox** (magnifying glass, camera, lock picks — specific tools, no improvising)
- A **timesheet** on the wall (budget, hours remaining, expenses so far)
- A **panic button** connected to the office manager (if pressed, wrap up immediately)

Then you say: "Work the case. Decide what to do at each step. Stop when you're done or when you hit a limit."

The detective thinks, acts, observes, thinks again. That's **ReAct** — Reasoning + Acting in a loop.

## The Pieces of the Agency

### The Case Brief (System Prompt)

A detailed document pinned above the detective's desk. It doesn't say "go to room 4, open drawer 3, photograph page 7." It says:

- "You are investigating privacy compliance for vendor X"
- "Here are your tools and what each one does"
- "Here is a recommended approach, but you decide"
- "Here are rules you must never break (stay on the suspect's property, always file a report)"
- "Here is your expense limit"

The detective reads this once at the start of the case and refers back throughout.

### The Notebook (Think-Act-Observe Loop)

Every few minutes, the detective:

1. **Thinks** — scribbles in their notebook: "I've searched 5 rooms. No financial records found. The study might have them."
2. **Acts** — picks up a tool and does something (searches the study)
3. **Observes** — writes down what they found ("Found 3 filing cabinets, one locked")
4. **Thinks again** — "The locked cabinet is interesting. Let me use the lock picks."

This loop continues until they either crack the case or hit a limit.

### The Office Manager's Dashboard (Guardrails)

The detective's manager sits in the next room watching a dashboard:

| Gauge | What it tracks | What happens when it hits the limit |
|-------|---------------|--------------------------------------|
| Expense meter | Money spent so far | "Wrap up with what you have" |
| Clock | Hours on the case | "Time's up — file your report now" |
| Moves counter | Total actions taken | "You've used all your moves — report" |
| Evidence counter | Items collected | "Storage full — stop collecting" |
| Panic button (remote) | Manager override | "Drop everything — file immediately" |

The critical design decision: **hitting any limit never means the case fails.** It means "file a partial report with whatever evidence you've gathered." A partial report is always better than nothing.

The panic button is wired to a separate system (a parameter store). The manager can press it from anywhere — even from home at 3am if they realise the detective is investigating the wrong company. The detective checks the button every few minutes. If it's been pressed, they stop immediately and file.

### The Toolbox

The detective has a locked toolbox with specific tools. They can't buy new ones mid-case:

| Tool | What it does | When to use it |
|------|-------------|----------------|
| Search a room | Sweep a location for evidence | First move — get the lay of the land |
| Fetch specific items | Go get known documents | When you know what's missing |
| Call in specialists | Send evidence to the lab for analysis | Once you have enough material |
| File the report | Write up findings and submit | Always at the end — even if evidence is thin |

### The Case Notes Format

The detective communicates with the office in a rigid format. Every update is a structured note:

- What I'm **thinking** (my reasoning)
- What I'm going to **do** (which tool, what target)
- What I **found** (the result)

No rambling. No ambiguity. The office can file and track every move.

---

## Variant: The Department of Specialists (Multi-Agent Fan-Out)

The single detective works brilliantly for sequential cases — search room A, find a lead, follow it to room B. But what about cases that need **thirteen different expert opinions on the same evidence simultaneously**?

### The Problem With One Detective

A large case lands: "Assess this building's security from every angle." One detective checking for fire hazards, then structural issues, then electrical safety, then plumbing, then locks, then CCTV... thirteen inspections, one after another. Takes all week. Each inspection is independent — they don't need each other's results.

### The Solution: A Department With Specialists

Instead of one generalist detective, you deploy a **department**:

1. **The Intake Clerk** reads the case file and produces four summary briefs:
   - What type of building is it? (structure)
   - What flows through it? (water, electricity, data)
   - What locks and alarms exist already? (existing protections)
   - Who lives there and what's valuable? (sensitive assets)

2. **Thirteen specialists** each receive the same briefs and inspect their one area — simultaneously, in parallel. The fire inspector doesn't wait for the plumber to finish. They all work at once.

3. **The Scorer** takes all thirteen specialist reports and rates each finding: how dangerous? how easy to exploit? how many people affected?

4. **The Critic** reviews the scores: "You rated this fire risk as low-danger but the building stores chemicals — reconsider." If the scores are wrong, they go back to the Scorer (maximum twice).

5. **The Report Writer** stitches everything into the final deliverable.

### Why Not One Big Detective?

| One Detective | Specialist Department |
|---------------|----------------------|
| Sequential — works for an hour | Parallel — thirteen inspections at once |
| Notebook fills up (forgets early findings) | Each specialist keeps focused notes |
| One mistake poisons the whole case | One bad specialist doesn't affect others |
| You pay senior rates for everything | Juniors do the bulk, seniors do the synthesis |
| Hard to debug — which part went wrong? | Failed specialist is immediately obvious |

### The Intake Clerk (Shared Context)

Before the specialists can work, someone reads the case file and digests it. Four intake clerks do this in parallel — one for structure, one for flows, one for existing protections, one for sensitive assets.

Each specialist then receives: the original case file + the four intake summaries. They don't re-read the whole thing — they get pre-digested context focused on their area.

### The Critic's Desk (Quality Gate)

After the Scorer assigns risk ratings, the Critic reviews them:

- "You rated this lock vulnerability as hard-to-exploit, but the lock is on a ground-floor window — it's trivial"
- "You rated this wiring issue as affecting all occupants, but it's in an unused wing — lower it"

If the Critic finds problems → back to the Scorer (maximum twice). This self-correction catches the most common failure: confidently wrong risk ratings.

### The Pay Structure (Cost Optimisation)

Not every job needs your most expensive specialist:

| Staff Level | What they do | Why this level |
|-------------|-------------|----------------|
| Junior analysts (cheap) | All thirteen inspections + scoring + critique | Focused, repetitive work — good enough |
| Senior partner (expensive) | Final recommendations + compliance opinion | Needs judgment, cross-referencing, nuance |

Result: the department costs a fraction of what it would if you put the senior partner on every task.

---

## When the Agency Can't Help

- **The answer is already known** — if the building was inspected last week and nothing changed, just re-read the old report. Don't send detectives.
- **You need an answer in 2 seconds** — detectives take minutes. If the client is standing at the door waiting, this isn't the service for them.
- **Perfection is required** — detectives make mistakes. If a wrong finding has catastrophic consequences, you need a human expert reviewing the detective's work, not just a critic loop.
- **The case is trivial** — "is this door locked?" doesn't need a detective with a toolbox and a timesheet. Just check the door.

## Summary

> Give the detective a case brief and a toolbox. Let them decide what to do next. Put guardrails on the wall. When the case splits into independent inspections, hire specialists and run them in parallel. Always file a report — even if a limit fires.

---

## Appendix A: Single-Agent ReAct Pseudocode

### Architecture Overview

```mermaid
graph TB
    subgraph Agency["The Detective Agency"]
        Brief[Case Brief<br/>System Prompt]
        Notebook[Notebook<br/>Conversation History]
        Loop[Think-Act-Observe Loop]
        Toolbox[Locked Toolbox<br/>4 registered tools]
        Dashboard[Manager's Dashboard<br/>Guardrails]
        Panic[Panic Button<br/>SSM Kill Switch]
    end

    subgraph External["Outside the Agency"]
        LLM[The Detective's Brain<br/>LLM - Bedrock]
        Target[The Target<br/>Websites / Systems]
        FileRoom[Filing Room<br/>S3 + DynamoDB]
    end

    Brief --> Loop
    Loop --> Dashboard
    Dashboard -->|"All clear"| LLM
    Dashboard -->|"Limit hit"| Toolbox
    LLM -->|"I'll do X"| Toolbox
    Toolbox --> Target
    Target -->|"Found this"| Notebook
    Notebook --> Loop
    Dashboard --> Panic
    Toolbox -->|"File report"| FileRoom
```

### The Case State (What the Detective Knows)

```mermaid
classDiagram
    class CaseState {
        +string targetUrl
        +string caseId
        +Map~string,Evidence~ collectedEvidence
        +AnalystReport[] analystFindings
        +string[] leadsToFollow
        +int movesUsed
        +int wallClockStart
        +UsageStats expenses
        +int evidenceCount
        +Message[] notebook
        +string currentPhase
    }
    class UsageStats {
        +int inputTokens
        +int outputTokens
        +float costUsd
    }
    class GuardrailLimits {
        +int maxMoves: 30
        +float maxCostUsd: 1.65
        +int maxWallClockSec: 500
        +int maxEvidence: 30
    }
    CaseState --> UsageStats
    CaseState --> GuardrailLimits
```

### The Guardrails Module

```typescript
// guardrails.ts — the manager's dashboard with a panic button

interface GuardrailResult {
  allowed: boolean;
  reason: string;
  forceReport: boolean;  // true = "stop, but file your report first"
}

class Guardrails {
  private panicCache: { pressed: boolean; checkedAt: number } = { pressed: false, checkedAt: 0 };

  constructor(private caseId: string, private limits: GuardrailLimits) {}

  async check(state: CaseState): Promise<GuardrailResult> {
    // Panic button — check every 5 seconds (cached to avoid hammering)
    if (await this.isPanicPressed()) {
      return { allowed: false, reason: 'Panic button pressed', forceReport: true };
    }

    // Expense budget
    if (state.expenses.costUsd >= this.limits.maxCostUsd) {
      return { allowed: false, reason: `Expense limit ($${this.limits.maxCostUsd}) reached`, forceReport: true };
    }

    // Clock
    const elapsed = (Date.now() - state.wallClockStart) / 1000;
    if (elapsed >= this.limits.maxWallClockSec) {
      return { allowed: false, reason: `Time limit (${this.limits.maxWallClockSec}s) exceeded`, forceReport: true };
    }

    // Moves
    if (state.movesUsed >= this.limits.maxMoves) {
      return { allowed: false, reason: `Move limit (${this.limits.maxMoves}) reached`, forceReport: true };
    }

    return { allowed: true, reason: '', forceReport: false };
  }

  private async isPanicPressed(): Promise<boolean> {
    const now = Date.now() / 1000;
    if (now - this.panicCache.checkedAt < 5) return this.panicCache.pressed;

    const pressed = await checkSsmParam(`/agent/kill-all`)
                 || await checkSsmParam(`/agent/kill/${this.caseId}`);
    this.panicCache = { pressed, checkedAt: now };
    return pressed;
  }
}
```

### The Think-Act-Observe Loop

```mermaid
sequenceDiagram
    participant M as Manager (Guardrails)
    participant D as Detective (Loop)
    participant B as Brain (LLM)
    participant T as Toolbox (Tools)
    participant N as Notebook (State)

    loop Every iteration
        D->>M: Check dashboard
        alt Limit hit or panic pressed
            M-->>D: "Wrap up NOW"
            D->>T: file_report(partial evidence)
        else All clear
            D->>B: "Here's my notebook. What next?"
            B-->>D: {thought, tool, args}
            D->>T: Execute chosen tool
            T-->>D: Observation result
            D->>N: Record observation
        end
    end
```

```typescript
// agentLoop.ts — the core think-act-observe cycle

async function runCase(targetUrl: string, caseId: string): Promise<Report> {
  const state: CaseState = initialState(targetUrl, caseId);
  const guardrails = new Guardrails(caseId, DEFAULT_LIMITS);

  state.notebook.push({ role: 'system', content: buildCaseBrief(DEFAULT_LIMITS) });

  while (true) {
    // 1. CHECK THE DASHBOARD
    const check = await guardrails.check(state);
    if (!check.allowed) {
      state.notebook.push({
        role: 'user',
        content: `LIMIT: ${check.reason}. File your report NOW with current evidence.`
      });
      await executeTool('file_report', {}, state);
      break;
    }

    // 2. THINK — detective consults their brain
    state.notebook.push({ role: 'user', content: buildCaseSummary(state) });
    const response = await callLlm(state.notebook);
    state.movesUsed++;
    state.expenses = addExpenses(state.expenses, response.usage);

    // 3. PARSE — extract the structured decision
    const action = parseResponse(response.text);
    state.notebook.push({ role: 'assistant', content: response.text });

    if (action.tool === 'done') break;

    // 4. ACT + OBSERVE — execute tool, record result
    const observation = await executeTool(action.tool, action.args, state);
    state.notebook.push({ role: 'user', content: `Observation:\n${observation}` });
  }

  return state.report;
}
```

### Tool Execution (Structured Results)

```typescript
// tools.ts — tools return results; the loop applies state changes

interface ToolResult {
  summary: string;
  stateUpdates?: Partial<CaseState>;
}

const TOOLBOX: Record<string, (args: any, state: Readonly<CaseState>) => Promise<ToolResult>> = {
  search_room: async (args, state) => {
    const budget = state.limits.maxEvidence - state.evidenceCount;
    const evidence = await crawlTarget(args.url, budget);
    return {
      summary: `Searched and found ${evidence.length} items. Total: ${state.evidenceCount + evidence.length}`,
      stateUpdates: {
        collectedEvidence: new Map([...state.collectedEvidence, ...evidence.map(e => [e.url, e] as const)]),
        evidenceCount: state.evidenceCount + evidence.length,
      },
    };
  },

  fetch_items: async (args, state) => {
    const urls = args.urls.filter((u: string) => !state.collectedEvidence.has(u));
    const budget = state.limits.maxEvidence - state.evidenceCount;
    const evidence = await fetchUrls(urls.slice(0, budget));
    return {
      summary: evidence.length > 0
        ? `Retrieved ${evidence.length} items. Total: ${state.evidenceCount + evidence.length}`
        : 'No new items found.',
      stateUpdates: evidence.length > 0 ? {
        collectedEvidence: new Map([...state.collectedEvidence, ...evidence.map(e => [e.url, e] as const)]),
        evidenceCount: state.evidenceCount + evidence.length,
      } : undefined,
    };
  },

  call_specialists: async (args, state) => {
    const results = await runSpecialists(state.collectedEvidence, args.specialist_ids);
    return {
      summary: formatFindings(results),
      stateUpdates: {
        analystFindings: [...state.analystFindings, ...results.reports],
        leadsToFollow: [...state.leadsToFollow, ...results.newLeads],
      },
    };
  },

  file_report: async (args, state) => {
    const report = await compileReport(state.analystFindings, state.collectedEvidence);
    await uploadReport(report, state.caseId);
    return { summary: 'Report filed.', stateUpdates: { report } };
  },
};

async function executeTool(name: string, args: any, state: CaseState): Promise<string> {
  const tool = TOOLBOX[name];
  if (!tool) return `Unknown tool: ${name}`;
  try {
    const result = await tool(args, state);
    if (result.stateUpdates) Object.assign(state, result.stateUpdates);
    return result.summary;
  } catch (e) {
    return `Tool error: ${e.message}`;
  }
}
```

---

## Appendix B: Multi-Agent Fan-Out Pseudocode

### Architecture Overview

```mermaid
graph TB
    subgraph Department["The Department"]
        CaseFile[Case File Arrives]
        Intake[Intake Clerks<br/>4 parallel — extract context]
        Specialists[13 Specialists<br/>All run simultaneously]
        Scorer[The Scorer<br/>Rate every finding]
        Critic[The Critic<br/>Challenge the ratings]
        ReportWriter[Report Writer<br/>Stitch final deliverable]
    end

    subgraph Staff["Staff Levels"]
        Junior[Junior Analysts<br/>Cheap model — bulk work]
        Senior[Senior Partner<br/>Expensive model — synthesis]
    end

    CaseFile --> Intake
    Intake --> Specialists
    Specialists --> Scorer
    Scorer --> Critic
    Critic -->|"Ratings OK"| ReportWriter
    Critic -->|"Ratings wrong (max 2×)"| Scorer
    
    Intake --> Junior
    Specialists --> Junior
    Scorer --> Junior
    Critic --> Junior
    ReportWriter --> Senior
```

### Sequence: The Full Department Workflow

```mermaid
sequenceDiagram
    participant C as Client (Trigger)
    participant I as Intake Clerks (4)
    participant S as Specialists (13)
    participant R as Scorer
    participant Cr as Critic
    participant W as Report Writer

    C->>I: Case file (design document)
    par Intake runs in parallel
        I->>I: Extract architecture
        I->>I: Extract data flows
        I->>I: Extract protections
        I->>I: Extract sensitive assets
    end
    I->>S: Shared context briefs

    par All 13 specialists simultaneously
        S->>S: Inspector A analyses
        S->>S: Inspector B analyses
        S->>S: ...
        S->>S: Inspector M analyses
    end
    S->>R: All findings (13 reports)

    R->>Cr: Scored findings
    alt Scores look wrong
        Cr->>R: "Reconsider these ratings"
        R->>Cr: Revised scores
    end
    Cr->>W: Validated findings
    W->>C: Final report
```

### The Intake Phase

```typescript
// intake.ts — 4 clerks digest the case file into focused briefs

interface IntakeBriefs {
  architecture: string;   // what type of building, components, deployment
  dataFlows: string;      // what flows through it, integrations
  protections: string;    // existing locks, alarms, guards
  sensitiveAssets: string; // who lives there, what's valuable
}

async function runIntake(caseFile: string): Promise<IntakeBriefs> {
  // All 4 run in parallel — same document, different extraction focus
  const [architecture, dataFlows, protections, sensitiveAssets] = await Promise.all([
    invokeAgent('architecture-clerk', caseFile),
    invokeAgent('dataflow-clerk', caseFile),
    invokeAgent('protections-clerk', caseFile),
    invokeAgent('assets-clerk', caseFile),
  ]);
  return { architecture, dataFlows, protections, sensitiveAssets };
}
```

### The Fan-Out Phase

```mermaid
graph LR
    subgraph Context["Shared Briefs"]
        B1[Architecture]
        B2[Data Flows]
        B3[Protections]
        B4[Sensitive Assets]
    end

    subgraph Specialists["13 Specialists (parallel)"]
        S1[Inspector A]
        S2[Inspector B]
        S3[Inspector C]
        S4[...]
        S5[Inspector M]
    end

    B1 --> S1
    B1 --> S2
    B1 --> S3
    B1 --> S4
    B1 --> S5
    B2 --> S1
    B2 --> S2
    B2 --> S3
    B2 --> S4
    B2 --> S5
```

```typescript
// fanout.ts — 13 specialists inspect simultaneously

const SPECIALIST_AREAS = [
  'fire-safety', 'structural', 'electrical', 'plumbing', 'locks',
  'surveillance', 'access-control', 'environmental', 'data-protection',
  'network-security', 'physical-security', 'compliance', 'privacy'
];

async function runSpecialists(caseFile: string, briefs: IntakeBriefs): Promise<Finding[]> {
  const context = `${caseFile}\n\n---\nBriefs:\n${JSON.stringify(briefs)}`;

  // Fire all 13 in parallel — each gets same context, different focus area
  const findings = await Promise.all(
    SPECIALIST_AREAS.map(area => invokeSpecialist(area, context))
  );
  return findings;
}

async function invokeSpecialist(area: string, context: string): Promise<Finding> {
  const response = await bedrock.invokeModel({
    modelId: 'amazon.nova-pro-v1',  // junior analyst — cheap
    body: JSON.stringify({
      prompt: `You are a ${area} specialist. Analyse ONLY ${area} concerns.
Distinguish between existing protections and recommended improvements.
Context:\n${context}`,
      max_tokens: 3000,
    }),
  });
  return parseFinding(area, response);
}
```

### The Critic Loop

```mermaid
sequenceDiagram
    participant S as Scorer
    participant C as Critic
    
    S->>C: Scored findings (risk ratings)
    C->>C: Review each rating
    alt Problems found (iteration 1)
        C->>S: "These 3 ratings are wrong because..."
        S->>S: Re-score with corrections
        S->>C: Revised ratings
        C->>C: Review again
        alt Still wrong (iteration 2 — final)
            C->>S: "These 2 still wrong"
            S->>S: Final re-score
            S->>C: Final ratings
            Note over C: Max iterations reached — accept as-is
        else OK now
            Note over C: Validated ✓
        end
    else All ratings look correct
        Note over C: Validated ✓
    end
```

```typescript
// critic.ts — validates risk scores, loops back if wrong (max 2 rounds)

const MAX_CRITIQUE_ROUNDS = 2;

async function scoreWithValidation(findings: Finding[]): Promise<ScoredFinding[]> {
  let scored = await runScorer(findings);

  for (let round = 0; round < MAX_CRITIQUE_ROUNDS; round++) {
    const critique = await runCritic(scored);
    if (critique.allValid) break;
    scored = await runScorer(findings, critique.corrections);
  }

  return scored;
}
```

### Cost Optimisation (The Pay Structure)

```typescript
// costs.ts — juniors for bulk, seniors for synthesis

/*
 * Full department assessment:
 *
 * Junior analysts (Nova Pro) — 21 calls:
 *   ~120K tokens total → ~$0.19
 *
 * Senior partner (Claude Sonnet) — 2 calls:
 *   ~28K tokens total → ~$0.28
 *
 * Department total: ~$0.47
 *
 * If senior did everything: ~$2.80 (6× more)
 * If junior did everything: ~$0.22 (but poor recommendations)
 *
 * Hybrid: 85% of the quality at 17% of the all-senior cost.
 */
```

### Progress Tracking

```mermaid
sequenceDiagram
    participant Agent as Detective/Department
    participant DDB as Progress Board (DynamoDB)
    participant UI as Client (Frontend)

    loop Every action
        Agent->>DDB: {phase, step, elapsed, cost}
    end
    loop Every 2 seconds
        UI->>DDB: Poll for updates
        DDB-->>UI: Latest progress
    end
```

```typescript
// progress.ts — real-time visibility into what the detective is doing

type ProgressCallback = (update: { phase: string; step: string; elapsed: number; cost: number }) => Promise<void>;

function dynamodbProgress(table: string, caseId: string): ProgressCallback {
  return async (update) => {
    await dynamodb.put({
      TableName: table,
      Item: { PK: `CASE#${caseId}`, SK: `PROGRESS#${Date.now()}`, ...update, ttl: now() + 86400 },
    });
  };
}
```
