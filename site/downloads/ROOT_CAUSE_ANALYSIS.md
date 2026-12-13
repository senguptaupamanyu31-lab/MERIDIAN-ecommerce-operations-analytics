# MERIDIAN | Root-Cause Analysis Framework

## Problem signal
The historical Olist analysis found an 8.1% late-delivery rate among eligible delivered orders. Late orders averaged 2.57/5 in reviews versus 4.29/5 for on-time orders. This is an association, not proof of causality.

## Driver tree: what may contribute to late delivery?

```mermaid
flowchart TD
 A[Late delivery] --> B[Seller processing]
 A --> C[Carrier handoff]
 A --> D[Transit and network]
 A --> E[Destination / last mile]
 A --> F[Order and product]
 A --> G[Planning and data]
 B --> B1[Dispatch lead time]
 B --> B2[Seller workload]
 C --> C1[Pickup missed]
 C --> C2[Handoff scan gap]
 D --> D1[Route distance]
 D --> D2[Network congestion]
 E --> E1[Remote coverage]
 E --> E2[Last-mile capacity]
 F --> F1[Bulky / fragile item]
 F --> F2[Multi-seller basket]
 G --> G1[ETA quality]
 G --> G2[Event visibility]
```

All branches are hypotheses requiring validation with event logs, interviews and operational data.

## 5 Whys (illustrative)
1. Why was an order late? A delivery milestone occurred after the estimated date.
2. Why did the milestone slip? A processing, handoff or transit stage may have taken longer than planned.
3. Why did that stage take longer? Capacity, routing, pickup or workload may have differed from plan.
4. Why was the risk not mitigated? A warning signal or accountable owner may not have been visible in time.
5. Why was ownership not visible? Exception capture and escalation may not be standardised.

This chain is a structured investigation prompt, not a factual diagnosis of Olist.

## Evidence required to validate causes
- Purchase, approval, seller handling, dispatch, carrier pickup and scan timestamps.
- Estimated delivery date history and ETA changes.
- Carrier, route, distance, service level and disruption data.
- Product weight, dimensions, fragility and packaging data.
- Seller capacity and order backlog.
- Customer support tickets and contact history.
- Region and category case-mix controls.

## Analysis design
Use a multivariable model or stratified comparisons to test whether lateness patterns remain after controlling for seller, state, category, order value, seasonality and distance. Report effect sizes, uncertainty and sample sizes. Avoid interpreting statistical significance as operational importance.
