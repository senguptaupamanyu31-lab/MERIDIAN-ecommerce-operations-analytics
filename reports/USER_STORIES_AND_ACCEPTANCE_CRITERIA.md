# User Stories & Acceptance Criteria

**Context:** Proposed delivery-exception workflow for a marketplace operations team. These are design requirements, not features observed in Olist.

| ID | User story | Acceptance criteria | Priority |
|---|---|---|---|
| US-01 | As an operations analyst, I want to see orders approaching their ETA so that I can intervene before they become late. | Configurable risk threshold; list shows order ID, ETA, seller, region and risk age; rule timestamp is visible. | Must |
| US-02 | As an exception owner, I want every exception assigned to a named owner so that accountability is clear. | New exception has owner or appears in an unassigned queue; owner changes are audited. | Must |
| US-03 | As an operations user, I want to classify an exception with a reason code so that recurring causes can be analysed. | Controlled reason-code list; Unknown allowed; reason can be updated with audit history. | Must |
| US-04 | As a regional manager, I want to filter exceptions by state and ageing so that I can prioritise regional workload. | Filters work together; counts reconcile to underlying exception records; missing state is identified. | Must |
| US-05 | As a seller operations manager, I want seller performance views with eligible volume so that I do not confuse volume with poor performance. | Each seller shows eligible exposures, late count and late rate; minimum-volume rule is visible. | Must |
| US-06 | As a team lead, I want overdue exceptions escalated so that unresolved cases receive attention. | SLA clock is visible; escalation occurs only after configured threshold; escalation event is logged. | Should |
| US-07 | As a customer support lead, I want approved customer communications linked to the exception so that customers receive consistent updates. | Message template is approved; send event and timestamp are logged; no unapproved auto-send. | Should |
| US-08 | As a BI analyst, I want KPI definitions and data freshness displayed so that managers interpret the dashboard correctly. | Metric definition, denominator, refresh timestamp and data-quality warning are accessible. | Must |
| US-09 | As an operations manager, I want to review resolved cases by reason and time-to-resolution so that process changes can be evaluated. | Closed cases retain reason, owner, created and resolved timestamps; median and percentile ageing can be reported. | Should |
| US-10 | As a product owner, I want a pilot cohort and baseline comparison so that scaling is evidence-based. | Cohort and baseline period are documented; success measures are agreed before pilot; limitations are reported. | Must |

## Definition of Done
- Requirements reviewed by the relevant operational owner.
- Metric logic validated against source records.
- Role-based access and privacy review completed.
- Audit history available for ownership/status/reason changes.
- UAT scenarios passed and known limitations documented.
