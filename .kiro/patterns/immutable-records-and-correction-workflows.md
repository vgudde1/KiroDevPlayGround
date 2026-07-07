# Immutable Records & Correction Workflows: ELI5

## The Problem

You run a pharmacy. A pharmacist fills a prescription: "30 tablets of Drug X, 10mg." The next day, they realise it should have been 5mg. They grab an eraser, rub out "10mg," and write "5mg." Problem solved — right?

Six months later, a patient has a bad reaction. The regulator asks: "What was originally dispensed? Was it changed? When? Who authorised it?" And nobody can answer, because the original entry was erased. There's no trace of what was there before, who changed it, or why.

In a pharmacy, this could kill someone. In accounting, it's fraud. In employment records, it's a legal liability. Anywhere the history matters, erasure is destruction.

## The Solution: Pen, Not Pencil

Imagine every entry in the ledger is written in **permanent ink**. Once written, nobody can erase it or write over it — not the pharmacist, not the manager, not even the owner. If something is wrong, you don't erase. You write a **correction note** on the next line:

- What was wrong
- What it should be
- Who noticed the error
- Who authorised the correction
- Why

The original entry stays forever. The correction sits alongside it. The **current truth** is the original + all corrections applied in order. Any inspector can reconstruct exactly what happened, when, and why — because nothing was ever erased.

## The Pieces of the Ledger

### The Entry Lifecycle

Every entry in the ledger goes through stages:

1. **Pencil draft** — the pharmacist is still writing. They can erase, scribble, start over. It hasn't been committed yet.
2. **Inked** — the pharmacist signs the entry. From this moment, the pencil eraser is locked away. The entry is permanent.
3. **Countersigned** — a second pharmacist checks and countersigns. Now it's doubly permanent.

If an error is found AFTER inking:
- You cannot erase
- You cannot write over
- You write a new correction entry on the next line
- A DIFFERENT person must authorise the correction

### The Correction Note

A correction is its own entry in the ledger — linked to the original but never replacing it:

| Field | What's written |
|-------|---------------|
| References entry | "#1042 — original prescription" |
| Correction ID | "C-1042-001" |
| What changed | "Dosage" |
| Was | "10mg" |
| Now | "5mg" |
| Reason | "Prescriber confirmed 5mg intended — transcription error" |
| Requested by | Pharmacist Jones (the one who noticed) |
| Authorised by | Pharmacist Smith (a DIFFERENT person) |
| Date | 2026-06-02 09:15 |

The original entry still says "10mg." The correction says "actually 5mg." The dispensing system shows "5mg (corrected)" with a link to the full history.

### The Four-Eyes Rule (Separation of Duties)

| Action | Who can do it | Who CANNOT do it |
|--------|--------------|-----------------|
| Write a draft entry | Any pharmacist | — |
| Ink the entry (submit) | The author | Anyone else |
| Countersign (approve) | A second pharmacist | The author |
| Request a correction | Any pharmacist | — |
| Authorise a correction | A second pharmacist | The one who requested it |
| Tear out a page (delete) | The owner, with justification | Everyone else |
| Remove an attached photo | Nobody | Everyone (append-only) |

The critical constraint: **you cannot countersign your own work.** The person who writes cannot approve. The person who requests a correction cannot authorise it. This is the defence against both mistakes and fraud.

### The Evidence Envelope

Entries often have attachments — photos of prescriptions, signed consent forms, lab results. These go into a sealed **evidence envelope** stapled to the entry:

- You can ADD documents to the envelope
- You can NEVER remove documents from the envelope
- Each document has its own timestamp and the name of who added it
- Even tearing out the page (deletion) doesn't open sealed envelopes

Why? Because the evidence is the legal proof. If a photo of the original prescription "disappeared," the legal value of the entire ledger is destroyed.

### The Margin Notes (Audit Trail)

In the margin of the ledger, a separate hand records every action in tiny writing:

```
09:00 | Entry #1042 | DRAFTED     | Pharmacist Jones | "New prescription"
09:05 | Entry #1042 | INKED       | Pharmacist Jones | "Dispensed"
09:10 | Entry #1042 | COUNTERSIGNED | Pharmacist Smith | —
Next day:
09:15 | Entry #1042 | CORRECTION REQUESTED | Pharmacist Jones | "Dosage wrong"
10:30 | Entry #1042 | CORRECTION AUTHORISED | Pharmacist Smith | "C-1042-001"
```

The margin notes are written in a different ink by a different hand. They cannot be erased either. They have their own retention period (often longer than the entries themselves — 7 years for regulatory).

---

## Reading the Ledger (Current vs History)

### The Current View

When someone asks "what's the current prescription?", the system:

1. Reads the original inked entry
2. Applies all authorised corrections in date order
3. Shows the result with a "corrected" marker if any corrections exist

```
┌─────────────────────────────────────────────────┐
│  Entry #1042 — 01 June 2026                     │
│                                                  │
│  Drug: Atenolol                                  │
│  Dosage: 5mg  ⓘ (corrected from 10mg)          │
│  Quantity: 30 tablets                            │
│  Patient: Ref #P-4421                            │
│                                                  │
│  [View correction history]                       │
└─────────────────────────────────────────────────┘
```

### The History View (Full Ledger Page)

```
┌─────────────────────────────────────────────────┐
│  Full History: Entry #1042                       │
│                                                  │
│  ● Original (inked 01 Jun 09:05)                │
│    Dosage: 10mg, Qty: 30                        │
│    Written by: Jones | Countersigned: Smith      │
│                                                  │
│  ● Correction C-1042-001 (authorised 02 Jun)    │
│    Dosage: 10mg → 5mg                           │
│    Reason: Transcription error (prescriber       │
│    confirmed 5mg intended)                       │
│    Requested: Jones | Authorised: Smith          │
│                                                  │
│  ● Evidence envelope (sealed)                    │
│    - Original prescription scan (01 Jun 09:01)   │
│    - Prescriber confirmation email (02 Jun 08:50)│
└─────────────────────────────────────────────────┘
```

---

## The Ledger With vs Without This System

| Without (Pencil) | With (Permanent Ink) |
|------------------|---------------------|
| Errors are erased — no history | Full trail of what was, what changed, why |
| Regulator asks "what happened?" — you can't answer | Complete reconstruction at any point in time |
| One person writes AND approves | Four-eyes rule enforced in code |
| Evidence can vanish | Sealed envelope — append only, never remove |
| "Who changed this?" — unknown | Margin notes record every action, every actor |
| Fraud is easy and invisible | Fraud requires collusion (two people) and leaves a trail |

## When Permanent Ink Doesn't Help

- **Notes on a whiteboard** — user preferences, draft documents, wiki edits. Nobody needs an audit trail of what colour theme you picked. Just erase and rewrite.
- **Calculated summaries** — if you can recompute something from the source data, immutability adds no value. Cache it, overwrite it, recompute when needed.
- **Machine readings every second** — sensor data, stock prices, telemetry. The correction workflow adds overhead that makes no sense for data that's never "wrong," just superseded.  But check if you need to keep all raw data due to regulatory requirements.
- **Early exploration** — in a prototype, you're changing everything constantly. Permanent ink on a sketch pad is counterproductive.

## Common Mistakes

| Mistake | What Goes Wrong | Fix |
|---------|----------------|-----|
| "Soft delete" pretending to be immutability | `deleted=true` still allows UPDATE | Use database-level conditions that reject any write on inked entries |
| Same person requests AND authorises corrections | Defeats the four-eyes rule | Enforce `authoriser ≠ requester` in code, not just policy |
| Evidence in the same store as the entries | Admin accidentally deletes evidence | Separate sealed storage with object-lock / write-once policy |
| Audit trail in the same ledger | Could be modified alongside entries | Separate store with no UPDATE/DELETE permissions |
| No expiry policy | Ledger grows forever, storage costs spiral | Define retention + auto-archive with advance warning |
| "The owner can edit anything" | Undermines the entire pattern | Even the owner uses the correction workflow — just with elevated authority |

## Summary

> Write in permanent ink. If something's wrong, don't erase — write a correction on the next line. A different person must authorise. Keep the evidence sealed. Record every action in the margins. Let any inspector reconstruct exactly what happened.

---

## Appendix A: Immutable Records Pseudocode

### Architecture Overview

```mermaid
graph TB
    subgraph Ledger["The Ledger (Database)"]
        Entry[Original Entry<br/>PK + SK: META]
        Corrections[Correction Notes<br/>PK + SK: COR#timestamp]
        Evidence[Evidence Envelope<br/>PK + SK: EVD#timestamp]
    end

    subgraph Service["The Dispensing Window (API)"]
        Write[Write Handler<br/>Enforce lifecycle rules]
        Correct[Correction Handler<br/>Enforce four-eyes rule]
        Read[Read Handler<br/>Apply corrections, return current truth]
    end

    subgraph AuditLog["The Margin Notes (Audit)"]
        Log[Separate, immutable log<br/>Every action recorded]
    end

    subgraph EvidenceStore["Sealed Envelope (Object-Lock Storage)"]
        Blob[Write-once blobs<br/>Photos, documents, signatures]
    end

    Write --> Entry
    Correct --> Corrections
    Write --> Log
    Correct --> Log
    Read --> Entry
    Read --> Corrections
    Evidence --> Blob
    Entry --> EvidenceStore
```

### The Entry Lifecycle (State Machine)

```mermaid
stateDiagram-v2
    [*] --> Draft: Create
    Draft --> Draft: Edit (author only)
    Draft --> Inked: Submit (author signs)
    Inked --> Countersigned: Approve (second person)
    Inked --> Draft: Return (second person)
    Countersigned --> CorrectionRequested: Error found
    CorrectionRequested --> CorrectionApplied: Authorised (different person)
    CorrectionRequested --> Countersigned: Rejected

    note right of Draft: Editable (pencil)
    note right of Inked: Locked (permanent ink)
    note right of Countersigned: Frozen forever
    note right of CorrectionApplied: Original unchanged,\ncorrection alongside
```

### The Write Handler (Enforcing Immutability)

```mermaid
sequenceDiagram
    participant P as Pharmacist
    participant API as Dispensing Window
    participant DB as Ledger (DynamoDB)

    P->>API: "Update entry #1042"
    API->>DB: Read current status
    DB-->>API: status = 'COUNTERSIGNED'
    API-->>P: 403 — "Cannot edit an inked entry. Use correction workflow."
```

```typescript
// write-handler.ts — only pencil drafts can be edited

async function updateEntry(entryId: string, changes: any, user: AuthUser) {
  const entry = await getEntry(entryId);

  // The permanent ink rule: once inked, no edits
  if (entry.status === 'INKED' || entry.status === 'COUNTERSIGNED') {
    throw new ForbiddenError('Cannot edit an inked entry. Use the correction workflow.');
  }

  // Only the author can edit their own pencil draft
  if (entry.status === 'DRAFT' && entry.authorId !== user.id) {
    throw new ForbiddenError('Only the author can edit their own draft.');
  }

  await applyUpdate(entryId, changes, user);
  await logAudit(entryId, 'EDITED', user);
}

// DynamoDB condition: the database-level enforcement (belt AND braces)
// This condition prevents writes even if the application code has a bug
const ALLOW_WRITE_CONDITION = '#status = :draft';
// Used as ConditionExpression on every UpdateItem call
// If status is anything other than DRAFT, DynamoDB itself rejects the write
```

### The Correction Workflow

```mermaid
sequenceDiagram
    participant J as Pharmacist Jones
    participant API as Dispensing Window
    participant DB as Ledger
    participant S as Pharmacist Smith
    participant Log as Margin Notes

    J->>API: Request correction (entry #1042, dosage 10→5)
    API->>DB: Write correction record (status: PENDING)
    API->>Log: "CORRECTION_REQUESTED by Jones"
    API->>S: Notify: "Correction awaiting your authorisation"

    S->>API: Authorise correction C-1042-001
    API->>API: Check: Smith ≠ Jones (four-eyes rule) ✓
    API->>DB: Update correction status → APPLIED
    API->>Log: "CORRECTION_AUTHORISED by Smith"
```

```typescript
// correction-handler.ts — the correction workflow with four-eyes enforcement

async function requestCorrection(entryId: string, correction: CorrectionInput, user: AuthUser) {
  const entry = await getEntry(entryId);

  if (entry.status !== 'COUNTERSIGNED') {
    throw new BadRequestError('Can only correct countersigned entries.');
  }

  const correctionRecord = {
    PK: `ENTRY#${entryId}`,
    SK: `COR#${new Date().toISOString()}`,
    correctionId: uuid(),
    field: correction.field,
    was: entry[correction.field],
    now: correction.newValue,
    reason: correction.reason,
    requestedBy: user.id,
    requestedAt: new Date().toISOString(),
    status: 'PENDING',
  };

  await putItem(correctionRecord);
  await logAudit(entryId, 'CORRECTION_REQUESTED', user);
  await notifyAuthorisers(entryId, correctionRecord);
}

async function authoriseCorrection(entryId: string, correctionId: string, user: AuthUser) {
  const correction = await getCorrection(entryId, correctionId);

  // THE FOUR-EYES RULE — enforced in code
  if (correction.requestedBy === user.id) {
    throw new ForbiddenError('Cannot authorise your own correction.');
  }

  await updateItem(correction.PK, correction.SK, {
    status: 'APPLIED',
    authorisedBy: user.id,
    authorisedAt: new Date().toISOString(),
  });

  await logAudit(entryId, 'CORRECTION_AUTHORISED', user);
}
```

### Reading the Current Truth

```mermaid
sequenceDiagram
    participant UI as Display
    participant API as Read Handler
    participant DB as Ledger

    UI->>API: "Show entry #1042"
    API->>DB: Query PK='ENTRY#1042' (all items on this page)
    DB-->>API: Original + 2 corrections + 3 evidence refs
    API->>API: Apply corrections in date order
    API-->>UI: Current truth + correction markers + evidence links
```

```typescript
// read-handler.ts — reconstruct current truth from original + corrections

async function getEntryWithCorrections(entryId: string): Promise<EntryView> {
  // One query gets everything: original + all corrections + evidence refs
  const items = await query(`ENTRY#${entryId}`);

  const original = items.find(i => i.SK === 'META');
  const corrections = items
    .filter(i => i.SK.startsWith('COR#') && i.status === 'APPLIED')
    .sort((a, b) => a.SK.localeCompare(b.SK)); // chronological by timestamp in SK
  const evidence = items.filter(i => i.SK.startsWith('EVD#'));

  // Apply corrections in order to get current truth
  const current = { ...stripKeys(original) };
  for (const cor of corrections) {
    current[cor.field] = cor.now;
  }

  return {
    current,
    hasCorrections: corrections.length > 0,
    corrections: corrections.map(stripKeys),
    evidence: evidence.map(stripKeys),
  };
}
```

### The Permission Matrix

```mermaid
graph LR
    subgraph Roles["Who"]
        Author[Author]
        Second[Second Pharmacist]
        Owner[Owner / Super Admin]
    end

    subgraph Actions["What"]
        Draft[Edit draft ✓]
        Ink[Ink / submit ✓]
        Counter[Countersign ✓]
        ReqCorr[Request correction ✓]
        AuthCorr[Authorise correction ✓]
        Delete[Delete entry ✓]
        AddEvd[Add evidence ✓]
        DelEvd[Delete evidence ✗]
    end

    Author --> Draft
    Author --> Ink
    Author --> ReqCorr
    Author --> AddEvd
    Second --> Counter
    Second --> ReqCorr
    Second --> AuthCorr
    Second --> AddEvd
    Owner --> ReqCorr
    Owner --> AuthCorr
    Owner --> Delete
    Owner --> AddEvd
```

### Database-Level Enforcement

```typescript
// The belt-and-braces approach: application code + database conditions

// Application code enforces business rules (readable, testable)
// Database conditions enforce immutability (cannot be bypassed even with a bug)

// Only allow updates to DRAFT entries
const ALLOW_EDIT: ConditionExpression = {
  ConditionExpression: '#status = :draft',
  ExpressionAttributeNames: { '#status': 'status' },
  ExpressionAttributeValues: { ':draft': 'DRAFT' },
};

// Only allow countersign by a DIFFERENT person than the author
const FOUR_EYES: ConditionExpression = {
  ConditionExpression: '#author <> :currentUser',
  ExpressionAttributeNames: { '#author': 'authorId' },
  // :currentUser supplied at runtime
};

// Prevent duplicate corrections (idempotency)
const NO_DUPLICATE: ConditionExpression = {
  ConditionExpression: 'attribute_not_exists(SK)',
};
```
