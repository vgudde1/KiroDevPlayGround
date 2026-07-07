# Single-Table DynamoDB: ELI5

## The Problem

You run a warehouse. You have four storage rooms: one for customer records, one for orders, one for products, one for shipments. When a customer asks "show me my orders with product names and shipping status," a clerk has to walk to three separate rooms, find the matching files in each, carry them all back to a desk, and staple them together.

That's a JOIN. At small scale it's fine. At 10 million orders, the clerk is sprinting between rooms all day and the customer is standing at the counter waiting.

## The Solution: One Room, Smart Shelving

Instead of four rooms, you have **one room** with a single shelving system. Everything goes on the same shelves — customers, orders, products, shipments — but the shelving is organised so that **items you'll ask for together sit next to each other**.

Customer Alice's shelf might look like:

| Shelf Label | Folder Tab | What's Inside |
|------------|-----------|---------------|
| `CUSTOMER#alice` | `PROFILE` | Alice's contact details |
| `CUSTOMER#alice` | `ORDER#2026-001` | Her January order |
| `CUSTOMER#alice` | `ORDER#2026-002` | Her March order |
| `CUSTOMER#alice` | `ORDER#2026-003` | Her June order |

One trip to the shelf — grab everything labelled `CUSTOMER#alice` — and you have the profile AND all orders in your hand. No walking between rooms. No stapling.

## The Pieces of the Warehouse

### The Shelving System (Partition Key + Sort Key)

Every item has two labels:

- **Shelf Label (Partition Key)** — which shelf it lives on. All items with the same shelf label are stored together physically, on the same rack, guaranteed.
- **Folder Tab (Sort Key)** — where on the shelf. Items are sorted by folder tab, so you can say "give me everything on this shelf where the tab starts with `ORDER#`."

Think of a street address:
- Shelf Label = "12 Oak Lane" (the house)
- Folder Tab = "bedroom / wardrobe / top drawer" (the precise spot inside)

### The Coloured Stickers (Entity Prefixes)

Every shelf label and folder tab starts with a sticker that tells you what type of thing it is:

```
CUSTOMER#alice  + PROFILE         → Alice's profile
CUSTOMER#alice  + ORDER#2026-001  → An order belonging to Alice
PRODUCT#widget  + DETAILS         → Widget product details
PRODUCT#widget  + REVIEW#r-001    → A review for the widget
```

The sticker convention means you never confuse a customer with a product with a shipment — even though they're all on the same shelves.

### The Cross-Reference Boards (Global Secondary Indexes)

"But what if I need to find all orders with status PENDING?" The primary shelving is by customer — great for "Alice's stuff," useless for "all pending orders."

So you hang a **cross-reference board** on the wall — a second index that points to the same items but organised differently:

| Board 1: By Status | Date | Points to |
|-------|------|-----------|
| `STATUS#pending` | `2026-06-01` | Alice's June order |
| `STATUS#pending` | `2026-06-03` | Bob's June order |
| `STATUS#shipped` | `2026-05-20` | Alice's March order |

| Board 2: By Product | Date | Points to |
|-------|------|-----------|
| `PRODUCT#widget` | `2026-06-01` | Alice's June order |
| `PRODUCT#gadget` | `2026-06-03` | Bob's June order |

Now you can answer "all pending orders" OR "all orders for widgets" — both single lookups on the wall boards.

The rule: **design your shelving around the questions you'll ask, not around what the items are.**

### The Access Pattern Catalogue

Before building any shelves, you list every question the warehouse will be asked:

| # | Question | Where to Look | Index |
|---|----------|---------------|-------|
| 1 | "Get Alice's profile" | Shelf `CUSTOMER#alice`, tab `PROFILE` | Main shelves |
| 2 | "Get all of Alice's orders" | Shelf `CUSTOMER#alice`, tabs starting with `ORDER#` | Main shelves |
| 3 | "All pending orders across everyone" | Board 1: `STATUS#pending` | Cross-reference board 1 |
| 4 | "All orders for product widget" | Board 2: `PRODUCT#widget` | Cross-reference board 2 |
| 5 | "Get one specific order by ID" | Shelf `ORDER#2026-001`, tab `DETAILS` | Main shelves |

If you can't answer a question from the main shelves or a board, you either need another board — or you've found a "walk the entire warehouse" situation (a scan), which is expensive.

### Hiding the Warehouse Internals (API Boundary)

Your items have `ShelfLabel`, `FolderTab`, `Board1Label`, `Board1Tab` — these are warehouse logistics. Your customers should never see them. Before handing anything out the service window:

```
Strip off: ShelfLabel, FolderTab, Board1Label, Board1Tab, Board2Label, Board2Tab
Hand out: orderId, status, productName, createdAt, ...
```

The outside world gets clean business data. The warehouse mechanics stay behind the counter.

---

## The Warehouse With vs Without This System

| Without (Four Rooms) | With (One Room, Smart Shelving) |
|----------------------|--------------------------------|
| "Get Alice's orders with products" = 3 room trips | One shelf pull |
| Performance degrades at scale | Same speed at any scale |
| Each room needs separate capacity planning | One room, one bill |
| Adding a relationship = adding a room | Adding a relationship = adding a folder tab |
| Flexible queries (any combination) | Must pre-plan your questions |
| Easy to understand (entity = room) | Counterintuitive (everything mixed together) |

## When This Warehouse Doesn't Work

- **You don't know the questions yet** — if you're exploring and running ad-hoc queries daily, the rigid shelving system fights you. Use a relational database where any JOIN is possible.
- **Analytics and reporting** — "what was our average order value last quarter grouped by region?" is a scan of the whole warehouse. Stream data to an analytics store instead.
- **Tiny dataset** — if you have 500 items, walking between four rooms takes milliseconds. The smart shelving adds complexity for no performance benefit.
- **Rapidly changing access patterns** — adding a new cross-reference board (GSI) is possible but costs money and time. If your questions change weekly, a flexible query engine is better.

## Common Mistakes

| Mistake | What Goes Wrong | Fix |
|---------|----------------|-----|
| Shelf label = entity type (e.g., `ORDERS`) | All orders on one shelf = bottleneck | Shelf label = specific identity (`CUSTOMER#alice`) |
| Handing out shelf labels through the service window | Customers see warehouse internals | Strip all key fields at the boundary |
| Walking the whole warehouse (table scan) | O(n) cost, scales badly | Add a cross-reference board (GSI) for that question |
| Too many boards (5+ GSIs) | Each board duplicates storage and write cost | Consolidate access patterns, use composite keys |
| Designing shelves around entities | One shelf per entity type = back to four rooms | Design shelves around ACCESS PATTERNS |
| Not listing questions first | Build the shelves, then discover you can't answer key questions | Write the access pattern catalogue BEFORE any code |

## Summary

> One room, smart shelving. Items you'll ask for together live next to each other. Design the shelving around the questions you'll ask, not around what the items are. Hang cross-reference boards for alternative questions. Hide the warehouse internals at the service window.

---

## Appendix A: Single-Table Pseudocode

### Architecture Overview

```mermaid
graph TB
    subgraph Warehouse["The Warehouse (DynamoDB Table)"]
        MainShelves[Main Shelves<br/>PK + SK]
        Board1[Cross-Reference Board 1<br/>GSI1PK + GSI1SK]
        Board2[Cross-Reference Board 2<br/>GSI2PK + GSI2SK]
    end

    subgraph Service["The Service Window (API)"]
        Handler[Handler<br/>Receives questions]
        Query[Query Builder<br/>Picks the right shelf/board]
        Strip[Key Stripper<br/>Hides internals]
    end

    subgraph Customer["Customer (Frontend)"]
        UI[Clean business data only]
    end

    UI --> Handler
    Handler --> Query
    Query --> MainShelves
    Query --> Board1
    Query --> Board2
    MainShelves --> Strip
    Board1 --> Strip
    Board2 --> Strip
    Strip --> UI
```

### Table Design

```mermaid
classDiagram
    class DynamoDBItem {
        +String PK : Shelf Label
        +String SK : Folder Tab
        +String GSI1PK : Board 1 Label
        +String GSI1SK : Board 1 Tab
        +String GSI2PK : Board 2 Label
        +String GSI2SK : Board 2 Tab
        +String entityType : What type of item
        +Object businessFields : The actual data
    }
```

```typescript
// schema.ts — the shelving plan

// How items are labelled for the main shelves
const SHELF_KEYS = {
  customer: (id: string) => ({ PK: `CUSTOMER#${id}`, SK: 'PROFILE' }),
  order:    (customerId: string, orderId: string) => ({ PK: `CUSTOMER#${customerId}`, SK: `ORDER#${orderId}` }),
  product:  (id: string) => ({ PK: `PRODUCT#${id}`, SK: 'DETAILS' }),
  review:   (productId: string, reviewId: string) => ({ PK: `PRODUCT#${productId}`, SK: `REVIEW#${reviewId}` }),
};

// How items are labelled for the cross-reference boards
const BOARD_KEYS = {
  byStatus:  (status: string, date: string) => ({ GSI1PK: `STATUS#${status}`, GSI1SK: date }),
  byProduct: (productId: string, date: string) => ({ GSI2PK: `PRODUCT#${productId}`, GSI2SK: date }),
};
```

### The Generic DB Layer

```typescript
// db.ts — the warehouse operations manual (used by all services)

async function putItem(item: Record<string, any>): Promise<void> {
  await dynamo.put({ TableName: TABLE, Item: sanitize(item) }).promise();
}

async function getItem(pk: string, sk: string): Promise<Record<string, any> | null> {
  const resp = await dynamo.get({ TableName: TABLE, Key: { PK: pk, SK: sk } }).promise();
  return resp.Item || null;
}

async function query(pk: string, skPrefix?: string, index?: string): Promise<Record<string, any>[]> {
  const pkAttr = index ? `${index}PK` : 'PK';
  const skAttr = index ? `${index}SK` : 'SK';

  const params: any = {
    TableName: TABLE,
    KeyConditionExpression: `#pk = :pk`,
    ExpressionAttributeNames: { '#pk': pkAttr },
    ExpressionAttributeValues: { ':pk': pk },
  };
  if (index) params.IndexName = index;
  if (skPrefix) {
    params.KeyConditionExpression += ` AND begins_with(#sk, :sk)`;
    params.ExpressionAttributeNames['#sk'] = skAttr;
    params.ExpressionAttributeValues[':sk'] = skPrefix;
  }

  const resp = await dynamo.query(params).promise();
  return resp.Items || [];
}

function stripKeys(item: Record<string, any>): Record<string, any> {
  return Object.fromEntries(
    Object.entries(item).filter(([k]) =>
      k !== 'PK' && k !== 'SK' && !k.startsWith('GSI')
    )
  );
}
```

### Using the Pattern (Order Service)

```mermaid
sequenceDiagram
    participant C as Customer
    participant H as Handler (API)
    participant DB as Warehouse (DynamoDB)
    participant S as Key Stripper

    C->>H: "Show me all my orders"
    H->>DB: query(PK='CUSTOMER#alice', SK begins_with 'ORDER#')
    DB-->>H: [{PK, SK, GSI1PK, GSI1SK, orderId, status, total, ...}, ...]
    H->>S: Strip warehouse keys
    S-->>C: [{orderId, status, total, createdAt}, ...]
```

```typescript
// order-service.ts — answering questions using the shelving system

async function getCustomerOrders(customerId: string): Promise<Order[]> {
  // One trip to the shelf — everything starting with ORDER#
  const items = await query(`CUSTOMER#${customerId}`, 'ORDER#');
  return items.map(stripKeys) as Order[];
}

async function getOrdersByStatus(status: string): Promise<Order[]> {
  // Cross-reference board 1 — organised by status
  const items = await query(`STATUS#${status}`, undefined, 'GSI1');
  return items.map(stripKeys) as Order[];
}

async function createOrder(customerId: string, input: CreateOrderInput): Promise<Order> {
  const orderId = uuid();
  const now = new Date().toISOString();

  const item = {
    // Main shelf placement
    ...SHELF_KEYS.order(customerId, orderId),
    // Cross-reference board entries
    ...BOARD_KEYS.byStatus('pending', now),
    ...BOARD_KEYS.byProduct(input.productId, now),
    // Business data
    orderId,
    customerId,
    productId: input.productId,
    productName: input.productName,  // denormalised for list views
    status: 'pending',
    total: input.total,
    createdAt: now,
    updatedAt: now,
  };

  await putItem(item);
  return stripKeys(item) as Order;
}
```

### Updating with Conflict Detection

```mermaid
sequenceDiagram
    participant A as Clerk A
    participant DB as Warehouse (DynamoDB)
    participant B as Clerk B

    A->>DB: Update order status (updatedAt condition: must be <= my version)
    DB-->>A: ✓ Accepted (nobody else changed it)

    B->>DB: Update same order (updatedAt condition: must be <= my version)
    DB-->>B: ✗ Rejected (409 — someone else updated it since you read it)
```

```typescript
// Optimistic locking — last-write-wins with clock guard

async function updateOrderStatus(customerId: string, orderId: string, newStatus: string): Promise<Order> {
  const now = new Date().toISOString();

  const result = await dynamo.update({
    TableName: TABLE,
    Key: { PK: `CUSTOMER#${customerId}`, SK: `ORDER#${orderId}` },
    UpdateExpression: 'SET #status = :status, #updated = :now, #gsi1pk = :newGsi1pk',
    ConditionExpression: 'attribute_exists(PK) AND #updated <= :now',
    ExpressionAttributeNames: { '#status': 'status', '#updated': 'updatedAt', '#gsi1pk': 'GSI1PK' },
    ExpressionAttributeValues: {
      ':status': newStatus,
      ':now': now,
      ':newGsi1pk': `STATUS#${newStatus}`,
    },
    ReturnValues: 'ALL_NEW',
  }).promise();

  return stripKeys(result.Attributes!) as Order;
  // If ConditionExpression fails → ConditionalCheckFailedException → return 409 to client
}
```
