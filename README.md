# The Hidden Cost of Growth
**Consulting-style e-commerce operations diagnostic | Python · PostgreSQL · Power BI · GitHub Pages**

A reproducible, evidence-led diagnostic using the public Olist Brazilian E-Commerce dataset. The investigation focuses on delivery reliability, seller performance, freight exposure and customer experience.

## What is included
- `analysis/run_analysis.py` — end-to-end Python analysis and chart generation.
- `data/processed/` — reviewed derived CSV outputs and summary metrics (raw data is excluded).
- `sql/` — PostgreSQL schema and hypothesis-analysis queries.
- `powerbi/POWER_BI_BUILD_GUIDE.md` — report pages, grain cautions and DAX starter measures.
- `site/` — static consulting-style portfolio website and evidence exhibits.
- `.github/workflows/pages.yml` — GitHub Actions build and GitHub Pages deployment. If Kaggle secrets are configured, it can refresh the analysis during the workflow.

## 1. Dataset
Download the Olist Brazilian E-Commerce dataset:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Extract the nine CSVs into `data/raw/` with original filenames. Raw data is intentionally excluded from Git to keep the repository lean.

## 2. Run the analysis locally
```bash
python -m venv .venv
## Website identity

The GitHub Pages site is branded **MERIDIAN — Business Intelligence & Strategy** and uses a premium editorial design system: warm ivory, forest green and terracotta, Playfair Display headlines, DM Sans body text and DM Mono labels. The site is a static presentation layer over the reproducible Python analysis outputs; it does not run Python or SQL in the browser.

# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python analysis/run_analysis.py
```
The script writes `data/processed/` outputs and refreshes `site/data/summary.json` plus chart images in `site/assets/`.

## 3. GitHub Pages deployment
1. Create a GitHub repository, e.g. `ecommerce-business-intelligence`.
2. Upload/commit the repository contents to the `main` branch.
3. In repository **Settings → Pages**, select **GitHub Actions** as the source.
4. In **Settings → Secrets and variables → Actions**, optionally add `KAGGLE_USERNAME` and `KAGGLE_KEY` to let GitHub Actions download the public Kaggle dataset and rerun the analysis automatically.
5. Push to `main` or run the workflow manually from **Actions**.
6. Your site will be published at `https://YOUR-USERNAME.github.io/REPOSITORY-NAME/`.

Without Kaggle secrets, the workflow deploys the already-committed summary and static exhibits. With Kaggle secrets, it downloads the source CSVs into the runner (not into the public Pages artifact), reruns the analysis and deploys the refreshed static outputs.

## 4. SQL
Create a PostgreSQL database. Load parent tables before child tables using `sql/01_schema.sql` as the target schema, then execute `sql/02_analysis_queries.sql` and `sql/03_hypothesis_analysis.sql`. Review the source CSV data types and key constraints before bulk loading. Geolocation should be treated separately and deduplicated/aggregated before joining.

## 5. Power BI
Use the curated CSVs in `data/processed/` as the first report inputs. Follow `powerbi/POWER_BI_BUILD_GUIDE.md` for report grain, pages and DAX. Power BI Desktop is required to author and save the `.pbix` report; GitHub Actions does not create PBIX files.

Do not use Power BI Publish to web unless you intend the report and underlying report data to be publicly accessible. Static charts are already included in the public site.

## Initial findings (from the uploaded dataset)
- 99,441 unique orders; 96,470 delivered orders had both actual and estimated delivery timestamps.
- 91.9% on-time among eligible delivered orders; 7,826 late.
- Reviewed on-time orders averaged 4.29/5 versus 2.57/5 for reviewed late orders.
- Freight charges were 16.6% of item value in aggregate; this is not a profit margin or actual carrier-cost ratio.
- Repeat-customer rate was 3.1% using `customer_unique_id` and the observed dataset window.

All results are descriptive and subject to the methodology notes in `site/data/summary.json`. They are not causal claims.

## Analytical guardrails
- Item value is not profit; Olist does not supply product acquisition cost or full operating cost.
- Freight charged is not necessarily the marketplace's actual logistics cost.
- Review association does not prove delivery delays caused low ratings.
- Seller metrics use distinct seller-order exposures; multi-seller orders can contribute to multiple sellers.
- Delivery timeliness excludes delivered orders with missing actual or estimated timestamps.
- Repeat-customer rate depends on the observation window and should not be interpreted as lifetime retention.

## License and attribution
The underlying Olist dataset is hosted on Kaggle. Review its dataset license and terms before redistributing source data. This repository does not include the raw CSVs.


## Business Analysis Deliverables

MERIDIAN also includes a proposed operating-model solution, extending the work beyond descriptive analytics. These are portfolio design artefacts based on the analysis; they do not describe an existing Olist workflow.

- `reports/MERIDIAN_Business_Requirements_Document.docx` — business context, scope, stakeholders, functional/non-functional requirements, business rules, acceptance criteria and pilot KPIs.
- `reports/PROCESS_MAPS.md` — evidence diagnostic, proposed TO-BE exception workflow, exception lifecycle and responsibility model.
- `reports/ROOT_CAUSE_ANALYSIS.md` — hypothesis tree, illustrative 5 Whys and evidence required to validate root causes.
- `reports/USER_STORIES_AND_ACCEPTANCE_CRITERIA.md` — prioritised user stories and definition of done.
- `reports/IMPLEMENTATION_ROADMAP.md` — illustrative 12-week discovery-to-evaluation plan and proposed RACI.
- `reports/BUSINESS_ANALYSIS_PACK.md` — consolidated analysis, process design, KPI dictionary and prioritisation framework.
- `reports/MERIDIAN_Management_Analysis_Workbook.xlsx` — executive summary, regional/category/seller tables, KPI dictionary, requirements, roadmap, action plan and data-quality inventory.
- `powerbi/POWER_BI_BUILD_GUIDE.md` — detailed Power BI page design, starter DAX, model-grain cautions and validation checklist.

### Proposed business solution

The proposed future-state workflow identifies orders approaching their estimated delivery date, creates an exception record, assigns an owner, applies reason codes, escalates unresolved cases and tracks resolution. This is a proposed solution requiring stakeholder discovery and operational data validation. The public Olist dataset does not contain live carrier events, internal support tickets or existing exception ownership.

### Additional analytical guardrails

- No quantified financial savings are claimed.
- Proposed pilot targets must be agreed after a current operational baseline is established.
- Root-cause branches are hypotheses; validate them with event logs, interviews and operational data.
- The proposed 12-week roadmap is illustrative, not a committed delivery estimate.
