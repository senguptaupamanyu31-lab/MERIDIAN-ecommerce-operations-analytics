# Initial findings — The Hidden Cost of Growth

**Source:** Uploaded Olist Brazilian E-Commerce Public Dataset.  
**Status:** Initial descriptive analysis; not a causal or financial audit.

## Executive readout
- 99,441 unique orders were present.
- 96,478 orders were marked delivered; 96,470 had both delivery timestamps needed for timeliness analysis.
- 7,826 of those 96,470 eligible delivered orders were late: an 8.1% late rate and 91.9% on-time rate.
- Late orders averaged 9.55 days after the estimated date (median 5.81 days).
- Orders delivered on time and matched to a review averaged 4.29/5; late orders averaged 2.57/5. The 1.73-point gap is a strong descriptive association. A two-sided Mann–Whitney U test returned a p-value below the floating-point display floor (<1e-300); this does not establish causality.
- Aggregate freight charges were BRL 2.25m against BRL 13.59m item value (16.6%). This is a freight-charge-to-item-value ratio, not profit margin or carrier cost.
- 3.1% of unique customer identities placed more than one order in the observed dataset window. This is not lifetime retention.

## Findings and implications

### F1 — Late delivery and review scores
The average review score was 4.29 for on-time orders and 2.57 for late orders. This supports investigating delivery experience as a customer-satisfaction risk. Confounders such as product category, order value, seller, region and seasonality should be controlled before drawing stronger conclusions.

### F2 — Geographic variation
Among states with at least 500 eligible delivered orders, MA had the highest observed late rate (19.7%, 141 of 717), followed by CE (15.3%, 196 of 1,279) and BA (14.0%, 457 of 3,256). The state pattern is a diagnostic lead, not proof that geography itself causes delay.

### F3 — Freight exposure
Among categories with at least 100 orders, Christmas supplies had the highest freight-to-item-value ratio (36.7%). Signaling and security (30.3%), food and drink (29.7%) and electronics (29.1%) followed. Product dimensions, weights, destination mix and basket composition should be examined before recommending packaging or carrier changes.

### F4 — Seller concentration
The top 10% of sellers ranked by late seller-order count accounted for 72.8% of late seller-order exposures and 63.3% of eligible seller-order exposures. Their late rate was 9.2%, versus 8.0% across seller-order exposures overall. The difference is modest; high volume explains part of the concentration. Use minimum-volume scorecards and root-cause checks rather than blanket penalties.

## Recommended next analyses
1. Multivariable model of review score with delivery lateness, seller, category, state, order value and purchase month.
2. Seller cohort comparison with confidence intervals and minimum eligible-order threshold.
3. Freight ratio adjusted for product weight, dimensions, destination and order basket.
4. Robustness checks for review aggregation, cancelled orders, missing delivery timestamps and observation-window effects.
5. Obtain actual carrier invoices, product costs and intervention costs before estimating savings or profit impact.
