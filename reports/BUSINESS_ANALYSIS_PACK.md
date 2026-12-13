# MERIDIAN | Business Analysis Pack

## 1. Scope and framing
This is a proposed operating-model case study built from historical public Olist data. It does not claim Olist currently uses or lacks the proposed workflow.

## 2. AS-IS diagnostic (evidence available)
The dataset supports a retrospective view of delivered versus estimated dates, seller-order exposure, customer-state delivery outcomes, freight charges relative to item value and order-level reviews. It does **not** expose the live operational steps, exception ownership, carrier event logs, support tickets or internal escalation rules. Therefore, an actual current-state process cannot be asserted from this dataset.

## 3. Proposed TO-BE process
1. Ingest order, seller, estimated-delivery and carrier-event data.
2. Apply a configurable at-risk rule.
3. Create an exception record and assign owner.
4. Triage using standard reason codes.
5. Investigate with seller / carrier / regional operations.
6. Take an approved action and communicate through customer support.
7. Record resolution and close.
8. Review weekly KPIs and recurring root causes.

## 4. Root-cause analysis — hypothesis tree
**Observed outcome:** late delivery.  
Potential branches to test:
- Seller processing: dispatch lead time, ready-to-ship delay, seller workload.
- Carrier handoff: pickup missed, handover scan gap, capacity.
- Transit: route distance, network congestion, transfer delays, weather or disruption.
- Destination: remote coverage, last-mile capacity, address quality.
- Order/product: bulky or fragile item, packaging, multi-item basket, category mix.
- Measurement/data: timestamp gaps, ETA quality, status-event delay.

These are hypotheses, not established causes. Validate with order-level event timestamps, carrier scans, seller processing data, geography/distance and operational interviews.

## 5. 5 Whys example (illustrative, not a factual root cause)
Problem: An order is delivered after the estimated date.
1. Why was it late? A delivery milestone occurred after the planned date.
2. Why did the milestone slip? The responsible handoff or transit stage may have taken longer than planned.
3. Why did that stage take longer? Capacity, routing, pickup or processing may have differed from plan.
4. Why was the risk not mitigated earlier? The warning signal or ownership may not have been visible.
5. Why was ownership not visible? The proposed workflow may not have standardised exception capture and escalation.
**Validation needed:** event logs, current SOPs, exception tickets and interviews. Do not present this illustrative chain as a proven diagnosis.

## 6. Proposed TO-BE controls
- Configurable risk threshold and transparent rule version.
- One exception ID per order-level issue; retain seller-order relationship for multi-seller orders.
- Named owner, status, next action and SLA timestamp.
- Standard reason codes plus free-text notes.
- Escalation for ageing exceptions.
- Weekly review of late rate, at-risk coverage, open exception ageing and repeat reasons.

## 7. KPI dictionary
| KPI | Definition | Grain | Guardrail |
|---|---|---|---|
| On-time rate | On-time eligible delivered orders / eligible delivered orders | Order | Exclude missing actual or estimated timestamps |
| Late rate | Late eligible delivered orders / eligible delivered orders | Order | State denominator explicitly |
| Average delay days | Mean actual minus estimated date for late orders | Order | Also report median / distribution |
| Review score | Mean order-level review score | Order | Association is not causation |
| Freight / item value | Sum freight charged / sum item price | Item/category | Not carrier cost or margin |
| Seller late rate | Late seller-order exposures / eligible seller-order exposures | Seller-order | Show sample size; multi-seller orders count for each seller |
| Exception ownership | Open exceptions with owner / all open exceptions | Exception | Define snapshot time |

## 8. Prioritisation framework
Use a transparent 1–5 scoring rubric for each proposed intervention:
- Customer impact (30%)
- Operational risk / exposure (25%)
- Evidence strength (20%)
- Feasibility (15%)
- Time to learn (10%)

Initial qualitative priority:
1. Regional exception diagnostics — high learning value; validate local causes before intervention.
2. Seller performance scorecards — high operational usefulness; control for volume and mix.
3. Freight category investigation — investigate product dimensions, destination mix and actual carrier invoices before cost action.

Scores should be assigned with stakeholders; do not fabricate quantified benefits.

## 9. Delivery roadmap
| Phase | Timing (illustrative) | Output | Gate |
|---|---|---|---|
| Discovery | Weeks 1–2 | Stakeholder interviews, current SOP, data map, validated problem | Sponsor confirms scope |
| Design | Weeks 3–4 | To-be workflow, reason codes, SLA, BRD sign-off | Operations and Product approval |
| Build / configure | Weeks 5–7 | Exception queue, data pipeline, dashboard, access controls | UAT entry criteria met |
| Pilot | Weeks 8–10 | Limited-region / seller cohort pilot and weekly review | Baseline and cohort agreed |
| Evaluate | Weeks 11–12 | KPI comparison, user feedback, root-cause learnings, scale decision | Go / adjust / stop |

Timeline is a planning assumption, not a committed delivery estimate.

## 10. User stories and acceptance criteria
See `USER_STORIES_AND_ACCEPTANCE_CRITERIA.md`.

## 11. Risks and dependencies
- Live ETA and carrier event data availability.
- Existing exception workflows and team ownership.
- Privacy and access controls for customer/order data.
- Seller volume and product mix confounding.
- No actual carrier cost or product cost in the public dataset.
- Need for a current pilot baseline and comparison design.
