# MERIDIAN | Proposed Implementation Roadmap

**Planning scenario:** 12-week pilot. Timing is illustrative and requires discovery, resourcing and technical validation.

| Phase | Timing | Activities | Deliverables | Exit gate |
|---|---|---|---|---|
| 1. Discover | Weeks 1–2 | Interview operations, seller ops, support, logistics and BI; map current SOPs; validate data availability | Stakeholder map, validated problem, data dictionary, baseline plan | Sponsor agrees problem and pilot scope |
| 2. Design | Weeks 3–4 | Confirm risk rule, reason codes, ownership, SLA, exception states, privacy and access | Signed-off BRD, process maps, metric definitions, UAT scenarios | Operations + Product approve design |
| 3. Build/configure | Weeks 5–7 | Create event ingestion, exception queue, ownership/status capture, dashboard and audit trail | Configured workflow, data pipeline, dashboard, test evidence | UAT entry criteria met |
| 4. Pilot | Weeks 8–10 | Launch for selected region/cohort; daily triage; weekly review; collect user feedback | Pilot log, KPI snapshots, issue register | Sufficient data and user adoption |
| 5. Evaluate | Weeks 11–12 | Compare with agreed baseline/cohort; assess unintended effects and effort; recommend scale/adjust/stop | Evaluation report and scale recommendation | Sponsor decision |

## RACI (proposed)

| Activity | Sponsor | Ops Lead | Regional/Seller Ops | Product/Engineering | BI Analyst | Support |
|---|---|---|---|---|---|---|
| Approve scope | A | R | C | C | C | C |
| Define operating rules | I | A/R | R | C | C | C |
| Build workflow | I | C | C | A/R | R | C |
| Define KPIs | I | A | C | C | R | C |
| Run pilot | I | A | R | C | R | R |
| Evaluate pilot | A | R | C | C | R | C |

R = Responsible; A = Accountable; C = Consulted; I = Informed.

## Pilot scorecard
- At-risk order capture coverage.
- Open exception ownership completeness.
- First-review SLA attainment.
- Median and 90th percentile exception age.
- Late delivery rate on a comparable eligible-order cohort.
- Reason-code completeness.
- User adoption and feedback.

Targets should be agreed after baseline measurement. Do not present the historical Olist dataset as a live operational baseline or claim savings before actual cost and intervention data are available.
