# MERIDIAN | Process Maps

These diagrams describe a **proposed future-state workflow**. The public Olist dataset does not contain enough information to reconstruct the actual current-state operational process.

## 1. Evidence-led current-state diagnostic (data view)

```mermaid
flowchart TD
 A[Historical Olist order records] --> B[Validate timestamps and order status]
 B --> C[Identify eligible delivered orders]
 C --> D[Compare actual vs estimated delivery]
 D --> E[Segment by region, seller and category]
 E --> F[Join order-level review scores]
 F --> G[Quantify patterns and limitations]
 G --> H[Management diagnostic]
```

## 2. Proposed TO-BE delivery exception workflow

```mermaid
flowchart TD
 A[Order and logistics events received] --> B{At-risk rule triggered?}
 B -- No --> C[Continue standard monitoring]
 C --> A
 B -- Yes --> D[Create exception record]
 D --> E[Assign owner and SLA]
 E --> F[Triage reason code]
 F --> G{Can owner resolve?}
 G -- Yes --> H[Take approved action]
 G -- No --> I[Escalate to seller, carrier or regional lead]
 I --> J[Investigate and agree action]
 J --> H
 H --> K[Record outcome and customer-support update]
 K --> L[Close exception]
 L --> M[Weekly KPI and root-cause review]
 M --> A
```

## 3. Exception status lifecycle

```mermaid
stateDiagram-v2
 [*] --> New
 New --> Investigating
 Investigating --> ActionRequired
 ActionRequired --> Investigating
 Investigating --> Resolved
 Resolved --> Closed
 New --> Closed: Duplicate / invalid
 Closed --> [*]
```

## 4. Swimlane responsibilities (conceptual)

| Stage | Operations analyst | Regional / seller ops | Logistics partner | Customer support |
|---|---|---|---|---|
| Detect | Review queue | — | Provide event feed | — |
| Triage | Assign owner / reason | Validate context | Investigate handoff | Check customer contact history |
| Resolve | Track SLA | Coordinate action | Provide recovery update | Send approved update |
| Close | Validate evidence | Confirm resolution | Close carrier action | Log communication |
| Learn | Publish KPI trends | Review recurring causes | Review carrier patterns | Share complaint themes |
