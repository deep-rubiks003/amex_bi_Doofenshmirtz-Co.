# KPI Intelligence Studio

KPI Intelligence Studio is a governed, notebook-style analytics prototype for Zomato Marketplace Intelligence. It turns natural-language business questions into deterministic data analysis, evidence-backed explanations, and practical next steps.

The prototype is designed around one central rule:

> The LLM explains verified evidence. It does not calculate quantitative truth.

The application demonstrates a Hex/Querio-inspired workflow:

```text
Explore data → ask a question → run governed analysis → inspect evidence → understand drivers → take action
```

This is a synthetic demonstration product. It does not contain live Zomato production data.

## What the product does

The product currently supports:

- A two-year Zomato-like marketplace dataset.
- Five governed KPI definitions.
- Five heterogeneous source datasets with different grains and refresh cadences.
- SQLite-backed source tables and workflow storage.
- KPI movement detection using deterministic statistics and business thresholds.
- Natural-language data questions for totals, averages, counts, rankings, dimensions, and city filters.
- City-level revenue analysis.
- Restaurant churn and average-rating lookup.
- Ranked contribution drivers.
- Persona-aware data access.
- Confidence and low-evidence fallback behavior.
- Structured Markdown narratives and tables.
- Gemini 3.6 Flash narrative generation through Google’s Gemini API.
- LLM health testing from the user interface.
- Feedback capture and action persistence.
- Runtime telemetry for model usage, latency, and estimated tokens.

## Product interface

The web application has three working areas.

### Explorer

The left Explorer contains live metadata from FastAPI:

- Data Sources
- Business Context
- KPI Catalog
- Governance and Actions

Selecting a source or KPI displays its metadata, including owner, grain, refresh cadence, quality, formula, drivers, threshold, and lineage.

### KPI Intelligence Studio

The center is the decision workspace. It contains:

- Active persona and access scope.
- Priority queue for the leading KPI movement.
- Governed KPI cards.
- Current value and variance against baseline.
- Materiality and confidence indicators.
- Overview tab.
- Evidence tab.
- Drivers tab.
- Actions tab.
- Lineage tab.
- Deterministic analysis trace.
- Source and semantic-contract explanation.
- Action owner and monitoring plan.

### Copilot

The right panel provides:

- Natural-language data questions.
- Persona-aware narratives.
- Formatted evidence tables.
- Confidence badges.
- Driver summaries.
- Action suggestions.
- Source labels.
- Trace logic.
- LLM health check.
- Latency and token telemetry.
- Thumbs-up and thumbs-down feedback.

## The three personas

The product intentionally contains only three personas. Each persona has a different decision purpose.

### Chief Revenue Officer

Focus:

- Revenue impact.
- Marketplace growth.
- Customer economics.
- Strategic prioritisation.

Access:

- All eight cities.
- All governed KPIs.

Expected narrative style:

- Short executive summary.
- Financial impact.
- Strategic risk.
- High-level recommended action.

### Data Analyst

Focus:

- KPI definitions.
- Analytical method.
- Source lineage.
- Baseline construction.
- Confidence and limitations.
- Reproducibility.

Access:

- All eight cities.
- All governed KPIs.

Expected narrative style:

- Detailed evidence.
- Query and calculation trace.
- Methodological caveats.
- Explicit distinction between contribution and causation.

### Regional Operations Manager

Focus:

- City operations.
- Delivery reliability.
- Restaurant partners.
- Order volume.
- Operational levers.

Access:

- Bengaluru.
- Mumbai.
- Delhi NCR.
- Revenue, Orders, and Delivery SLA KPIs.

Expected narrative style:

- Operational issue.
- Affected city.
- Controllable lever.
- Owner.
- Monitoring plan.

The active persona is shown in both the center workspace and the Copilot. The application also displays the active access scope and confirms that the access policy was applied before analysis.

## Data architecture

The backend generates, stores, and loads the following source tables.

### Zomato Orders Lakehouse

Grain: order-cuisine-city-day  
Refresh: hourly  
Linked KPIs: Revenue, Orders

Fields include:

- Date
- Order Date
- City
- Cuisine
- Restaurant Segment
- Platform
- Marketing Channel
- Order Status
- Gross Order Value
- Discount Amount
- Net Order Value
- Revenue
- Orders
- Delivery Fee
- Customer Rating

### Zomato Delivery Events

Grain: delivery-event-city-day  
Refresh: hourly  
Linked KPI: Delivery SLA

Fields include:

- Date
- City
- Rain Flag
- Restaurant Prep Time
- Rider Wait Time
- Distance KM
- Delivery Minutes
- Completed Order
- Under 35 Min
- Delivery SLA

### Zomato Growth Warehouse

Grain: campaign-city-week  
Refresh: weekly  
Quality scenario: latest marketing spend is intentionally delayed  
Linked KPI: Customer Acquisition Cost (CAC)

Fields include:

- Date
- Week
- City
- Campaign
- Marketing Spend
- Impressions
- Clicks
- New Customers
- Conversion Rate
- Customer Acquisition Cost (CAC)

### Zomato Product Analytics

Grain: platform-city-day  
Refresh: daily  
Linked KPI: Active Users (Zomato Dining)

Fields include:

- Date
- City
- Platform
- Acquisition Channel
- Active Users (Zomato Dining)
- Repeat Users
- Sessions
- Searches

### Restaurant Partner Registry

Grain: restaurant-segment-city-week  
Refresh: weekly  
Linked capability: partner health and availability

Fields include:

- Date
- Snapshot Date
- Restaurant ID
- Restaurant Name
- City
- Restaurant Segment
- Active Restaurants
- New Onboarded
- Churned
- Churn Reason
- Avg Rating
- Menu Availability Rate

## Governed KPI definitions

The KPI contract is stored in `backend/semantic_layer.py`.

| KPI | Source | Grain | Formula | Materiality threshold |
|---|---|---|---|---:|
| Revenue | Zomato Orders Lakehouse | Daily | `sum(net_order_value)` | 5% |
| Orders | Zomato Orders Lakehouse | Daily | `count(distinct order_id)` | 8% |
| Customer Acquisition Cost (CAC) | Zomato Growth Warehouse | Weekly | `marketing_spend / new_customers` | 10% |
| Delivery SLA | Zomato Delivery Events | Daily | `orders_delivered_under_35_min / completed_orders` | 5% |
| Active Users (Zomato Dining) | Zomato Product Analytics | Daily | `count(distinct active_user_id)` | 15% |

The contract also defines:

- Drivers.
- Source system.
- KPI grain.
- Materiality threshold.
- Whether the KPI is a newly introduced metric.
- Allowed persona access.

## How quantitative truth is produced

The system separates responsibilities between deterministic analytics and the LLM.

### Deterministic processing

Python, pandas, SQLite, and business rules perform:

- Source selection.
- Persona filtering.
- Metric selection.
- Dimension selection.
- Date filtering.
- Grouping.
- Aggregation.
- Ranking.
- City-level revenue calculations.
- Baseline comparison.
- Variance calculation.
- Z-score analysis.
- Materiality detection.
- Contribution analysis.
- Confidence classification.

### LLM processing

Gemini 3.6 Flash is used for:

- Narrative synthesis.
- Persona-specific wording.
- Plain-language explanations.
- Formatting the supplied evidence.
- Explaining limitations.

Gemini is explicitly instructed to:

- Use only the evidence package.
- Never invent numbers or causes.
- Distinguish contribution from causation.
- Format requested records as Markdown tables.
- Abstain when evidence is low, sparse, missing, or contradictory.

If Gemini is unavailable, the deterministic fallback renderer still returns the result and evidence.

## Natural-language questions

The query engine in `backend/query_engine.py` supports schema-aware questions over the available data.

### Revenue questions

```text
the worst city in terms of revenue
```

```text
show revenue by city
```

```text
which city has the highest revenue?
```

```text
show revenue for Mumbai
```

```text
show revenue by cuisine
```

### Order questions

```text
which city has the most orders?
```

```text
show orders by cuisine
```

```text
how many orders are there in Bengaluru?
```

### Restaurant questions

```text
give me churned restaurants and their average rating
```

```text
what is the average rating by city?
```

```text
how many restaurants churned?
```

### Delivery questions

```text
which city has the worst delivery SLA?
```

```text
show average delivery minutes by city
```

```text
what is the average restaurant prep time?
```

### Growth and product questions

```text
show CAC by city
```

```text
which campaign acquired the most new customers?
```

```text
show active users by platform
```

```text
what all data do you have?
```

## Example decision flow

### Question

```text
the worst city in terms of revenue
```

### Deterministic result

The system:

1. Identifies Revenue as the metric.
2. Identifies City as the dimension.
3. Applies the active persona’s city entitlement.
4. Aggregates revenue for the latest 30-day window.
5. Sorts cities in ascending order.
6. Calculates each city’s orders and share of revenue.
7. Selects the lowest-revenue city.
8. Creates an evidence package.
9. Sends the evidence package to Gemini for narrative synthesis.

### Evidence shown to the user

- City ranking.
- Revenue.
- Orders.
- Share of revenue.
- Date range.
- Confidence.
- Calculation method.
- Limitation that ranking does not prove causation.

## Running the backend

The backend requires Python 3.10 or newer.

From PowerShell:

```powershell
cd "C:\Users\deept\Downloads\New folder (2)\backend"

python -m pip install fastapi uvicorn pandas numpy requests

$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

python -m uvicorn main:app --reload --port 8000
```

The API will be available at:

```text
http://localhost:8000
```

FastAPI documentation is available at:

```text
http://localhost:8000/docs
```

The API key must be configured in the same terminal that starts FastAPI. The frontend does not receive the key.

## Running the frontend

Open a second terminal:

```powershell
cd "C:\Users\deept\Downloads\New folder (2)\frontend"
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

For a production build:

```powershell
npm run lint
npm run build
npm run start
```

## Database behavior

The SQLite database is:

```text
backend/kpi_studio.sqlite3
```

On startup, the backend checks whether the required source tables exist and whether the data has the expected historical coverage and restaurant fields. If the database is outdated, the synthetic source data is regenerated and written to SQLite.

The database contains:

- Source tables.
- Feedback records.
- Action records.

The generated data is seeded, so repeated generation produces a consistent demo shape while still representing realistic variation.

## API endpoints

### Catalog

```text
GET /api/catalog/sources
GET /api/catalog/context
GET /api/catalog/kpis
```

### KPI analysis

```text
GET /api/metrics?persona_name=Executive
GET /api/insights?persona_name=Executive
GET /api/kpis?persona_name=Executive
GET /api/kpi_data/{kpi_name}?persona_name=Executive
```

### Copilot

```text
POST /api/copilot/query
```

Example request:

```json
{
  "persona_name": "Executive",
  "question": "Which city has the lowest revenue?"
}
```

### LLM health

```text
POST /api/llm/health
```

Example request:

```json
{
  "test_message": "Reply with exactly: OK"
}
```

### Workflow

```text
POST /api/feedback
POST /api/actions
```

## LLM health check

The Copilot contains a basic LLM Health Check panel.

Use:

```text
Reply with exactly: OK
```

The panel reports:

- Request status.
- Response message.
- Latency.
- Active model.
- Authentication or provider errors.

The configured model is:

```text
gemini-3.6-flash
```

## Handling quota and provider errors

If Gemini returns a 429 error:

1. Check the Google AI Studio project connected to the API key.
2. Confirm the project has available quota.
3. Confirm billing is enabled for that project if using paid access.
4. Confirm the terminal running FastAPI has the new key.
5. Stop and restart FastAPI after changing the environment variable.
6. Check the Google AI Studio Usage and Rate Limits pages.

Creating a new API key in the same project does not create a new quota pool. Gemini quotas are associated with the project.

The product still returns deterministic evidence if Gemini is unavailable. A provider failure should not prevent the user from receiving a calculated table or ranking.

## Security behavior

The prototype demonstrates persona-based regional access.

The Regional Operations Manager is restricted to:

```text
Bengaluru
Mumbai
Delhi NCR
```

Filtering is applied in the backend before the evidence package is created and before evidence is sent to Gemini.

The current prototype does not yet implement production authentication, database-native row-level security, column masking, SSO, or enterprise audit logging.

Never commit API keys to this repository. If a key has been exposed, revoke it and create a replacement.

## Round 2 requirement mapping

| Requirement | Current status |
|---|---|
| Detect material KPI movements | Implemented with thresholds and z-scores |
| Prioritise material movements | Basic priority queue in the center workspace |
| Reconcile heterogeneous sources | Source catalog and multiple grains implemented; full join reconciliation is future work |
| Rank explanatory drivers | Implemented for city contribution and KPI drivers |
| Persona-specific narratives | Implemented through three personas and Gemini prompting |
| Traceable evidence | Implemented through source, method, baseline, confidence, and lineage surfaces |
| Communicate uncertainty | Implemented with confidence reasons and fallback behavior |
| Abstain when evidence is insufficient | Implemented for sparse or missing evidence scenarios |
| Recommend practical actions | Implemented as a structured action workspace with persistence |
| Learn from feedback | Feedback is stored; automated model/rule learning is future work |
| Security constraints | Prototype persona filtering implemented |
| Cost and latency telemetry | Basic telemetry implemented |
| Data drift monitoring | Future work |
| Causal inference | Not implemented; the product explicitly avoids unsupported causal claims |
| Forecasting | Future work |
| Charts and visual exploration | Basic workspace exists; richer generated charts are future work |
| Collaboration and publishing | Future work |

## Recommended demo sequence

1. Open the Explorer and show the five Zomato data sources.
2. Click a source and show owner, grain, freshness, quality, and lineage.
3. Show the center workspace as the CRO.
4. Ask: `what all data do you have?`
5. Ask: `the worst city in terms of revenue`.
6. Show the city table and deterministic evidence.
7. Open the Drivers tab.
8. Switch to the Data Analyst persona.
9. Show the updated persona banner and Evidence tab.
10. Switch to the Regional Operations Manager persona.
11. Show the restricted city scope.
12. Ask: `show revenue by city`.
13. Open the Actions tab and accept the proposed action.
14. Run the LLM Health Check.
15. Submit feedback using the thumbs-up or thumbs-down controls.
16. Explain that the LLM narrates evidence while deterministic code produces the numbers.

## Project structure

```text
.
├── backend/
│   ├── data_generator.py      # Two-year synthetic Zomato data
│   ├── engine.py              # KPI movement and driver analysis
│   ├── llm_service.py         # Gemini 3.6 Flash and deterministic fallback
│   ├── main.py                # FastAPI routes and persona enforcement
│   ├── query_engine.py        # Natural-language query planning and aggregation
│   ├── semantic_layer.py      # KPI contracts and persona definitions
│   ├── storage.py             # SQLite catalog, source tables, actions, feedback
│   └── kpi_studio.sqlite3     # Local generated database
├── frontend/
│   ├── src/app/               # Next.js application shell
│   ├── src/components/
│   │   ├── LeftSidebar.tsx    # Explorer and catalog details
│   │   ├── NotebookCanvas.tsx # Center decision workspace
│   │   └── RightCopilot.tsx   # Conversational copilot and health check
│   ├── src/lib/api.ts         # Backend API client
│   └── src/types/             # Frontend types
└── README.md
```

## Prototype limitations

This project is suitable for a demonstration and evaluation prototype. It is not yet a production analytics platform.

Current limitations include:

- SQLite and in-memory pandas execution rather than a cloud warehouse.
- Basic deterministic natural-language parsing rather than a complete semantic parser.
- No user authentication or SSO.
- No database-native RLS.
- No full source-to-source reconciliation graph.
- No causal inference engine.
- No automated forecast model.
- No continuous evaluation dashboard.
- Feedback is persisted but does not automatically update rules or models.
- Action acceptance is persisted, but external task-management integrations are not connected.
- Rich charts, saved notebooks, publishing, scheduled alerts, and collaboration are future extensions.

## Suggested next production steps

1. Replace SQLite with a governed warehouse connection.
2. Add a formal semantic-query planner with validated JSON plans.
3. Generate actual SQL and return it in the evidence package.
4. Add source reconciliation metrics and freshness warnings.
5. Add revenue waterfall and generated charts.
6. Add confidence calibration and evaluation datasets.
7. Add database-level RLS and column masking.
8. Add caching, rate limiting, model fallback routing, and cost budgets.
9. Add saved analyses, sharing, comments, and scheduled alerts.
10. Add outcome tracking to compare predicted and actual action impact.
