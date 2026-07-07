# Data Contracts: ELI5

## The Problem

You're building a house. Three contractors are working simultaneously:

- The **plumber** installs pipes and calls them "hot-water-feed" and "cold-water-feed"
- The **electrician** wires sockets and calls the same rooms "zone-A" and "zone-B"
- The **roofer** marks their joists with completely different reference numbers

None of them shared naming conventions. When the plumber asks the electrician "which circuit feeds the kitchen hot water?" — blank stares. They're building the same house, but each has a private language for the same things.

That's what happens when your database, API, and frontend are built by different people without a shared reference. The database stores `created_at` (snake_case). The API returns `createdAt` (camelCase). The frontend expects `creation_date`. Three layers, three names, one broken feature.

## The Solution: One Blueprint, All Trades

Before any contractor picks up a tool, the architect produces a **single blueprint** that names every pipe, wire, and joist. Every contractor reads the same blueprint. If it's called "kitchen-hot" on the blueprint, the plumber writes "kitchen-hot" on the pipe, the electrician references "kitchen-hot" in the circuit diagram, and the building inspector checks for "kitchen-hot" in the compliance report.

That's a **Data Contract** — one document that defines every field, across every layer, with one name, one type, and one classification.

## The Pieces of the Blueprint

### The Master Sheet (Field Mapping Table)

The core of the contract is a table that maps every field across all layers:

| Foundation (DB) | Walls (API) | Roof (Frontend) | Sensitivity | Notes |
|-----------------|-------------|-----------------|-------------|-------|
| PK | — | — | Internal | `CUST#<id>` — hidden from all trades |
| SK | — | — | Internal | `PROFILE` — hidden from all trades |
| customer_id | customerId | customerId: string | Standard | UUID |
| full_name | fullName | fullName: string | **Sensitive** | Encrypted at rest |
| email | email | email: string | **Sensitive** | Encrypted at rest |
| plan_tier | planTier | planTier: string | Standard | 'free' / 'pro' / 'enterprise' |
| created_at | createdAt | createdAt: string | Standard | ISO 8601 UTC |

Every row answers: "What is this field called at each layer? Who can see it? How must it be stored?"

### The Classification Stamps

Every field gets a stamp that determines how it's handled:

| Stamp | Storage Rule | API Rule | Audit Rule |
|-------|-------------|----------|------------|
| **Internal** | Any | Never exposed — stripped at the wall | Not logged |
| **Standard** | Default encryption | Visible to authenticated users | Standard access log |
| **Sensitive** | Customer-managed key (CMK) | Visible to authenticated users | Enhanced logging |
| **Restricted** | CMK + access justification | Visible only to specific roles | Every access logged with reason |

The plumber doesn't need to remember which pipes need extra insulation. The blueprint has a red stamp next to them. The electrician doesn't need to remember which circuits need RCD protection. The blueprint says so.

### The "Hidden From All Trades" Rule

Some fields exist only inside the foundation — structural keys that no other layer should know about. In the blueprint:

- `PK` → listed as "Internal — hidden from API and frontend"
- `SK` → listed as "Internal — hidden from API and frontend"
- `GSI1PK` → listed as "Internal — hidden from API and frontend"

This means: when data passes through the wall (API boundary), these fields are physically stripped. The roof (frontend) never sees the foundation's internal structure.

### Who Reads Which Column

| Contractor | Which columns they care about |
|-----------|-------------------------------|
| Foundation team (DB/Infra) | Foundation + Sensitivity columns |
| Wall team (API) | Foundation + Walls + Sensitivity columns |
| Roof team (Frontend) | Walls + Roof columns |
| Building inspector (Security) | Sensitivity column — are all Sensitive fields encrypted? |
| Compliance officer | Sensitivity + Notes — retention periods, GDPR flags |

Everyone reads the same document. They just focus on their columns.

---

## The Build Order Rule

The blueprint is drawn **before** any contractor picks up a tool:

```
Architect's brief → Blueprint → Foundation → Walls → Roof
(Requirements)    (Contract)   (Database)    (API)   (Frontend)
```

If a field isn't on the blueprint, it doesn't exist. If the roofer needs a new skylight (a new field), they don't just cut a hole — they go back to the blueprint, add it, get it signed off, and THEN all three trades implement it together.

This prevents:
- The plumber adding pipes nobody else knows about
- The electrician wiring circuits that don't match the sockets
- The roofer expecting beams that were never installed

---

## The Blueprint With vs Without

| Without (No Contract) | With (Single Blueprint) |
|----------------------|------------------------|
| "What's this field called in the API?" — ask a colleague | Look at column 2 |
| Database has fields the frontend never uses | Every field has a purpose across all layers |
| Sensitive data found by accident in a pen test | Sensitivity marked on day 1, encrypted by default |
| API returns internal DB keys to the client | Hidden fields explicitly listed and stripped |
| New developers spend days mapping layers | Blueprint is the onboarding document |
| Drift between layers grows silently | CI validation catches drift immediately |

## When This Blueprint Doesn't Work

- **You're still sketching** — in a spike or prototype, the field list changes every hour. Write the contract once the design stabilises.
- **One person builds everything** — if you're the plumber, electrician, AND roofer, the contract lives in your head. The ceremony has no audience.
- **Someone else drew the blueprint** — if you're consuming an external API, you adapt to THEIR contract, not the other way around. Document the mapping, but don't pretend you control it.
- **The system is read-only / no persistence** — if there's no database layer, the contract simplifies to just API → Frontend. Still useful, but lighter.

## Common Mistakes

| Mistake | What Happens | Fix |
|---------|-------------|-----|
| Blueprint written AFTER the code | Drift already baked in, contract becomes documentation not governance | Write contract FIRST, code second |
| No sensitivity column | Security review becomes an archaeological dig | Add classification on day 1 |
| Inconsistent naming ("createdAt" in DB, "created_at" in API) | Runtime bugs, confusing debugging | One canonical name per field (contract decides) |
| Contract lives in a wiki nobody checks | Drift returns within weeks | Contract lives IN THE REPO, validated in CI |
| No "Hidden" classification | Internal keys leak to the frontend | Explicitly list every field that must be stripped |
| Different version of truth per team | "But the Figma says..." | One document. Link everything else back to it. |

## Summary

> Draw the blueprint before picking up tools. One document, all layers, one name per field. Mark what's sensitive, mark what's hidden. Build against it, validate against it, update it before adding anything new.

---

## Appendix A: Data Contract Pseudocode

### The Blueprint Structure

```mermaid
graph TB
    subgraph Blueprint["The Blueprint (Data Contract)"]
        Fields[Field Mapping Table<br/>DB → API → Frontend]
        Classification[Classification Stamps<br/>Internal / Standard / Sensitive]
        AccessPatterns[Access Pattern Catalogue<br/>What questions will be asked?]
        ChangeLog[Change Log<br/>Who changed what, when]
    end

    subgraph Layers["The Three Trades"]
        DB[Foundation Team<br/>Database / Terraform]
        API[Wall Team<br/>Backend Handlers]
        FE[Roof Team<br/>Frontend Types]
    end

    subgraph Validation["CI Validation"]
        Check[Contract Checker<br/>Do all layers match?]
    end

    Blueprint --> DB
    Blueprint --> API
    Blueprint --> FE
    DB --> Check
    API --> Check
    FE --> Check
    Check -->|Drift detected| Blueprint
```

### The Document Template

```mermaid
sequenceDiagram
    participant A as Architect
    participant C as Contract (markdown)
    participant DB as Foundation (DB team)
    participant API as Walls (API team)
    participant FE as Roof (Frontend team)
    participant CI as Inspector (CI pipeline)

    A->>C: Write initial contract
    C->>DB: "Build these tables with these fields"
    C->>API: "Expose these fields, strip these, encrypt those"
    C->>FE: "Here are your TypeScript types"
    
    par All teams build in parallel
        DB->>DB: Implement
        API->>API: Implement
        FE->>FE: Implement
    end

    DB->>CI: Push code
    API->>CI: Push code
    FE->>CI: Push code
    CI->>C: Validate all layers match contract
    alt Drift found
        CI-->>A: "API returns 'create_date' but contract says 'createdAt'"
    else All match
        CI-->>A: ✓ Contract validated
    end
```

### Contract File Structure

```typescript
// Example: DATA-CONTRACT.md parsed into structured form

interface ContractField {
  dbField: string | null;          // null = doesn't exist in DB
  apiField: string | null;         // null = stripped at boundary (hidden)
  frontendType: string | null;     // null = never reaches frontend
  classification: 'internal' | 'standard' | 'sensitive' | 'restricted';
  notes: string;
}

interface DataContract {
  entity: string;
  version: string;
  fields: ContractField[];
  accessPatterns: AccessPattern[];
  changeLog: ChangeEntry[];
}

// Example entity:
const customerContract: DataContract = {
  entity: 'Customer',
  version: '1.2',
  fields: [
    { dbField: 'PK',          apiField: null,         frontendType: null,                classification: 'internal',  notes: 'CUST#<id> — stripped' },
    { dbField: 'SK',          apiField: null,         frontendType: null,                classification: 'internal',  notes: 'PROFILE — stripped' },
    { dbField: 'customerId',  apiField: 'customerId', frontendType: 'customerId: string', classification: 'standard',  notes: 'UUID' },
    { dbField: 'fullName',    apiField: 'fullName',   frontendType: 'fullName: string',   classification: 'sensitive', notes: 'Encrypted with CMK' },
    { dbField: 'email',       apiField: 'email',      frontendType: 'email: string',      classification: 'sensitive', notes: 'Encrypted with CMK' },
    { dbField: 'planTier',    apiField: 'planTier',   frontendType: 'planTier: string',   classification: 'standard',  notes: 'free | pro | enterprise' },
    { dbField: 'createdAt',   apiField: 'createdAt',  frontendType: 'createdAt: string',  classification: 'standard',  notes: 'ISO 8601 UTC' },
  ],
  accessPatterns: [],
  changeLog: [],
};
```

### The Boundary Stripper (API Layer)

```mermaid
graph LR
    subgraph Foundation["Database Response"]
        Raw["{PK, SK, GSI1PK, customerId, fullName, email, planTier, createdAt}"]
    end

    subgraph Wall["API Boundary"]
        Strip[Strip 'internal' fields]
    end

    subgraph Roof["Client Response"]
        Clean["{customerId, fullName, email, planTier, createdAt}"]
    end

    Raw --> Strip --> Clean
```

```typescript
// boundary.ts — enforces the contract at the API wall

function applyContract(item: Record<string, any>, contract: DataContract): Record<string, any> {
  const result: Record<string, any> = {};

  for (const field of contract.fields) {
    // Skip internal fields — they never cross the boundary
    if (field.classification === 'internal') continue;
    // Skip fields with no API representation
    if (!field.apiField) continue;

    const dbValue = field.dbField ? item[field.dbField] : undefined;
    if (dbValue !== undefined) {
      result[field.apiField] = dbValue;
    }
  }

  return result;
}
```

### CI Validation Script

```mermaid
sequenceDiagram
    participant CI as CI Pipeline
    participant C as Contract Parser
    participant DB as Terraform Files
    participant API as Handler Code
    participant FE as TypeScript Types

    CI->>C: Parse DATA-CONTRACT.md
    C->>DB: Check: do DynamoDB attributes match?
    C->>API: Check: do response fields match?
    C->>FE: Check: do TypeScript interfaces match?
    
    alt All match
        C-->>CI: ✓ PASS
    else Drift detected
        C-->>CI: ✗ FAIL — list mismatches
    end
```

```typescript
// validate-contract.ts — runs in CI on every push

function validateContract(contract: DataContract): ValidationResult {
  const errors: string[] = [];

  // 1. Check: no internal fields appear in API responses
  for (const field of contract.fields) {
    if (field.classification === 'internal' && field.apiField !== null) {
      errors.push(`${field.dbField} is 'internal' but has an API field — should be null`);
    }
  }

  // 2. Check: all sensitive fields have encryption configured
  for (const field of contract.fields) {
    if (field.classification === 'sensitive' && !field.notes.includes('ncrypt')) {
      errors.push(`${field.dbField} is 'sensitive' but notes don't mention encryption`);
    }
  }

  // 3. Check: naming consistency (no snake_case in API if frontend uses camelCase)
  for (const field of contract.fields) {
    if (field.apiField && field.apiField.includes('_')) {
      errors.push(`${field.apiField} uses snake_case — should be camelCase per convention`);
    }
  }

  return { valid: errors.length === 0, errors };
}
```
