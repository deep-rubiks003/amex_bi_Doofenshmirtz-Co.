# KPI Intelligence-to-Action Engine

## Detailed Business Proposal: Problem Framing and Solution Design

## 1. Executive Product Definition

The KPI Intelligence-to-Action Engine is a governed analytics product that detects meaningful business-performance changes, explains the most likely drivers, communicates the findings in role-specific language, and recommends practical actions.

It is designed for organizations that already have dashboards, reports, warehouses, and operational systems—but still require analysts and business leaders to manually answer four recurring questions:

1. What changed?
2. Why did it change?
3. What should we do about it?
4. How confident should we be in that conclusion?

The product combines deterministic metric logic, data-quality controls, statistical analysis, traditional machine learning, causal methods where appropriate, governed business context, retrieval, and carefully bounded large language model (LLM) capabilities.

The LLM is not treated as the source of quantitative truth. Quantitative results are calculated by trusted data and analytical services. The LLM interprets approved evidence, retrieves relevant context, produces persona-specific narratives, and helps users interact with the system.

The product’s central output is an evidence-backed decision recommendation:

> **Driver → Controllable lever → Recommended action → Expected impact → Owner → Confidence → Monitoring plan**

This turns KPI monitoring from a passive reporting activity into a governed intelligence-to-action workflow.

---

## 2. Problem Framing

### 2.1 The business problem

Most organizations can see that a KPI moved, but cannot quickly and reliably explain the movement or agree on the next action. Performance data is commonly distributed across finance, sales, marketing, product, operations, supply chain, customer-support, and external-event systems.

These systems differ in:

- Refresh cadence: real time, hourly, daily, weekly, or monthly.
- Grain: transaction, order, customer, product, campaign, region, or executive summary.
- Historical coverage: several years in one source and only a few weeks in another.
- Definitions: different interpretations of revenue, active customer, conversion, churn, margin, or utilization.
- Calendars: fiscal periods, retail calendars, calendar months, holidays, and time zones.
- Hierarchies: product, geography, customer, channel, and organizational rollups.
- Data quality: missing records, late-arriving data, duplicates, changing identifiers, and inconsistent dimensions.

As a result, a visible movement in one KPI can have multiple interacting explanations. Revenue may change because of price, volume, product mix, discounting, marketing demand, supply availability, customer churn, competitive pressure, seasonality, or a combination of these factors.

The operational cost is high. Analysts spend time reconciling definitions, extracting data, building one-off analyses, validating findings, and rewriting the same insight for different stakeholders. Business users receive dashboards but still depend on analysts for interpretation. By the time an explanation is available, the opportunity to act may have passed.

### 2.2 Why existing dashboards are insufficient

Traditional dashboards are effective at displaying known metrics and trends. They are less effective at completing the full intelligence-to-action cycle because they usually do not:

- Prioritize which movements deserve attention.
- Reconcile data from sources with different grains and freshness.
- Distinguish statistical unusualness from business materiality.
- Separate correlation, contribution, and causal evidence.
- Explain conflicting or missing evidence.
- Adapt insight depth to the person receiving it.
- Connect a driver to an authorized business lever and owner.
- Record whether a recommendation was accepted, rejected, corrected, or acted upon.
- Abstain clearly when the available evidence is insufficient.

Conversational analytics tools can make questions easier to ask, but a natural-language answer is not automatically a trustworthy answer. Without governed definitions, traceable calculations, access controls, and confidence handling, an LLM may produce a plausible explanation that is numerically incorrect, unsupported by the data, or inappropriate for the user’s decision rights.

### 2.3 The product opportunity

The opportunity is to create a trusted reasoning layer above existing data and BI investments. The engine does not require an organization to replace its warehouse, dashboards, or operational systems. Instead, it connects those systems through a governed KPI and business-context layer.

The engine provides a consistent workflow:

```text
Heterogeneous data sources
        ↓
Data reconciliation and KPI semantics
        ↓
Material movement detection
        ↓
Driver analysis and evidence scoring
        ↓
Persona-specific narrative and action recommendation
        ↓
Human feedback, monitoring, and learning
```

### 2.4 Design principles

The product is governed by the following principles:

1. **Evidence before language** — narratives can only use approved analytical outputs and retrieved business context.
2. **Deterministic truth for numbers** — KPI values, comparisons, contributions, thresholds, and impacts come from governed calculations.
3. **Materiality over noise** — prioritize movements based on business impact and statistical relevance.
4. **Explicit uncertainty** — communicate confidence, competing hypotheses, data limitations, and abstention decisions.
5. **Actionability by design** — every recommendation must connect a likely driver to a controllable lever, owner, and monitoring plan.
6. **Persona-aware delivery** — executives, analysts, and operators receive different levels of detail and different actions.
7. **Security as part of reasoning** — the system must not use restricted data to generate an answer a user is not entitled to see.
8. **Human learning loop** — user corrections and outcomes improve rules, prioritization, and recommendation quality.
9. **Cost and latency discipline** — use the least expensive and fastest method that is appropriate for the question.

---

## 3. Product Scope

### 3.1 Core product capabilities

The product consists of eight connected capabilities:

1. **Source and context integration**
   - Connects warehouse tables, BI semantic layers, CRM, marketing, finance, operations, product analytics, and approved external-event sources.
   - Stores source ownership, freshness, quality, lineage, access rules, and historical coverage.

2. **Governed KPI semantic layer**
   - Defines what each KPI means, how it is calculated, which dimensions it supports, and which business rules apply.
   - Prevents the engine from comparing incompatible metrics or aggregating data incorrectly.

3. **Movement detection and prioritization**
   - Detects unusual, material, or strategically important KPI movements.
   - Ranks movements using magnitude, business value, statistical evidence, persistence, scope, and urgency.

4. **Driver analysis**
   - Decomposes movements into contributions from relevant dimensions and business drivers.
   - Selects analytical methods based on the KPI, data availability, and question type.

5. **Evidence and confidence engine**
   - Links every claim to source data, query output, analytical method, freshness, and lineage.
   - Detects conflicting evidence, sparse history, missing data, and weak attribution.

6. **Narrative and decision workspace**
   - Generates role-specific explanations, charts, evidence citations, alternative hypotheses, and recommended next steps.
   - Supports dashboards, proactive alerts, conversational questions, and analyst review workflows.

7. **Action recommendation system**
   - Maps drivers to controllable levers, decision rights, owners, constraints, expected impact, and monitoring plans.
   - Allows users to accept, modify, reject, assign, or defer actions.

8. **Feedback, evaluation, and telemetry**
   - Captures user feedback, corrections, action outcomes, latency, model calls, token usage, cost, and quality metrics.
   - Supports continuous evaluation and detection of model, data, and business-rule drift.

### 3.2 Prototype boundary

The first working prototype should demonstrate:

- Three to five connected KPIs.
- Two or three data sources with different grains or refresh cadences.
- One multi-factor KPI movement with known or simulated drivers.
- At least two personas with different narratives and recommended actions.
- One low-confidence scenario where the system asks for clarification or abstains.
- One sparse-history or newly launched KPI scenario.
- One role-based access or entitlement scenario.
- Evidence for freshness, method, contribution, confidence, lineage, and access scope.
- A clear separation between LLM and non-LLM processing.
- Runtime telemetry for latency, model calls, token usage, and estimated cost.

---

## 4. Solution Design

### 4.1 High-level architecture

The recommended architecture is a hybrid platform that reuses the organization’s existing data and BI investments while adding specialized intelligence services.

```text
┌─────────────────────────────────────────────────────────────┐
│ User experiences                                             │
│ Executive alerts │ Analyst workspace │ Conversational Q&A   │
│ Dashboard embedding │ Workflow and action review            │
└─────────────────────────────┬───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│ Insight orchestration layer                                  │
│ Intent understanding │ Workflow routing │ Persona policy     │
│ Evidence selection │ Narrative generation │ Action assembly  │
└───────────────┬─────────────────────────┬───────────────────┘
                │                         │
┌───────────────▼───────────────┐ ┌───────▼───────────────────┐
│ Analytical services           │ │ Governance and trust       │
│ KPI detection                 │ │ Semantic contracts         │
│ Contribution analysis         │ │ Lineage and citations      │
│ Forecasting                   │ │ Confidence and abstention │
│ Causal inference              │ │ Security and audit         │
│ Rules and constraints          │ │ Quality and drift checks   │
└───────────────┬───────────────┘ └───────┬───────────────────┘
                │                         │
┌───────────────▼─────────────────────────▼───────────────────┐
│ Governed data and context layer                              │
│ KPI store │ Feature store │ Metadata │ Business ontology    │
│ Source freshness │ Access policies │ Feedback and outcomes  │
└─────────────────────────────┬───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│ Source systems                                               │
│ Warehouse/lakehouse │ CRM │ Finance │ Marketing │ Operations  │
│ Product analytics │ BI semantic layer │ External context     │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Source integration and reconciliation

The engine begins with a source registry. Each source is described by:

- Owner and business domain.
- Table, API, dashboard, or semantic-layer location.
- Grain and primary identifiers.
- Refresh schedule and last successful refresh.
- Historical coverage.
- Data-quality score.
- Allowed dimensions and measures.
- Row-, column-, and domain-level access policies.
- Lineage to downstream KPIs.

Reconciliation is performed before analysis. The engine aligns:

- Time zones and reporting calendars.
- Fiscal and calendar periods.
- Product, customer, geography, and channel hierarchies.
- Entity identifiers across systems.
- Currency, units, and exchange-rate assumptions.
- Late-arriving and restated records.
- Duplicate and missing records.
- Source freshness and snapshot timing.

When sources cannot be safely reconciled, the engine does not silently blend them. It marks the limitation, reduces confidence, separates the analyses, or abstains.

### 4.3 KPI semantic contract

Every supported KPI should have a lightweight but enforceable semantic contract. The contract is the product’s definition of quantitative truth.

```yaml
kpi_id: net_revenue
name: Net Revenue
definition: Recognized revenue after discounts, returns, and credits
formula: gross_revenue - discounts - returns - credits
grain: order_line
default_dimensions:
  - product
  - region
  - channel
  - customer_segment
time_basis: fiscal_week
comparison_basis: prior_year_same_period
drivers:
  - price
  - volume
  - mix
  - discount_rate
  - returns
materiality:
  absolute_change: 50000
  relative_change: 0.05
  business_impact: 25000
freshness_sla: 24h
allowed_methods:
  - contribution_analysis
  - anomaly_detection
  - forecast_deviation
lineage:
  - finance.orders
  - finance.returns
access_policy: finance_revenue_policy
```

The contract should also support:

- Null and missing-value behavior.
- Aggregation rules and non-additive measures.
- Valid dimensions and hierarchy levels.
- Approved filters and exclusions.
- Business-rule versioning.
- Ownership and certification status.
- Known limitations and sparse-history flags.
- Data retention and sensitivity classifications.

### 4.4 Detecting and prioritizing KPI movements

The engine continuously evaluates KPI observations at approved grains and time windows. It creates an insight candidate when a movement meets one or more conditions:

- Absolute change exceeds a business threshold.
- Relative change exceeds a percentage threshold.
- Value falls outside an expected forecast interval.
- Value is statistically unusual for its historical pattern.
- Movement persists across multiple periods.
- Movement affects a high-value segment or strategic objective.
- Movement is associated with a known operational event.
- Movement creates a material risk even if the percentage change is small.

The priority score can combine:

```text
Priority = business impact × urgency × confidence of detection × strategic relevance
```

The exact score should remain interpretable. Users should be able to see why a movement was prioritized.

The detector should distinguish:

- **Signal**: evidence that a movement is unusual or material.
- **Severity**: expected business consequence.
- **Persistence**: whether the movement is temporary or sustained.
- **Scope**: how broadly the movement is distributed.
- **Novelty**: whether the pattern is new.

A movement can be statistically significant but commercially immaterial, or commercially material but statistically difficult to detect because of sparse history. The product should preserve both dimensions rather than collapsing them into one label.

### 4.5 Driver analysis and analytical method selection

The engine uses a method registry. Each analytical method declares what question it answers, what data it requires, its assumptions, and how its evidence should be interpreted.

| Question | Preferred method | Output |
|---|---|---|
| Which segments contributed to the movement? | Contribution and decomposition analysis | Absolute and percentage contribution |
| Is the movement unusual? | Anomaly detection and forecast deviation | Expected range and anomaly score |
| Did the mix of products or customers change? | Mix-shift analysis | Mix contribution by segment |
| Did a campaign or intervention likely affect the KPI? | Experiment analysis or causal inference | Estimated incremental effect and uncertainty |
| Is there a known operational explanation? | Business-rule reasoning and event matching | Rule-backed hypothesis |
| Could external events explain the movement? | Retrieval plus temporal correlation screening | Contextual hypothesis, not automatic causation |
| What should a decision-maker do? | Constraint and lever mapping | Action recommendation |

The method-selection service considers:

- KPI type and formula.
- Available history and sample size.
- Grain compatibility.
- Data freshness and quality.
- Whether the question is descriptive, predictive, or causal.
- Whether an intervention or comparison group exists.
- Security restrictions.
- Required latency and cost.

The engine must label evidence correctly. A contribution analysis can show what segments accounted for a change; it does not prove that a segment caused the change. Causal claims require an appropriate design, such as an experiment, quasi-experiment, difference-in-differences analysis, or another justified method.

### 4.6 Multi-factor movement explanation

For a KPI such as revenue, the engine may analyze:

- Price effect.
- Volume effect.
- Product or customer mix effect.
- Discount and promotion effect.
- Availability or stock-out effect.
- Marketing exposure and conversion.
- Customer acquisition, retention, or churn.
- Seasonality and calendar effects.
- Regional or channel shifts.
- Competitive or external events.

The product should present a ranked set of drivers rather than a single overconfident explanation. A typical output might be:

```text
Revenue decreased 8.4% week over week.

Primary supported contribution:
- Volume decline contributed approximately 5.1 percentage points.
- Two high-value regions accounted for 68% of the volume decline.

Secondary supported contribution:
- Discounting increased, reducing net revenue by approximately 1.7 percentage points.

Competing hypothesis:
- Marketing traffic also declined, but attribution is incomplete because campaign data is one day behind revenue data.

Confidence: Medium.
Recommended next step: validate regional availability and campaign delivery before changing pricing.
```

### 4.7 Confidence, uncertainty, and abstention

Confidence is calculated from evidence quality, not generated by the LLM. It should consider:

- Data completeness.
- Source freshness.
- Historical sample size.
- Agreement between analytical methods.
- Stability of the result under reasonable assumptions.
- Strength of attribution or causal design.
- Conflicting signals.
- Access-related exclusions that may limit the analysis.
- Model calibration performance on historical cases.

Recommended confidence states:

- **High**: multiple reliable sources agree, data is fresh, and the method is appropriate.
- **Medium**: evidence is directionally consistent but incomplete or subject to meaningful assumptions.
- **Low**: evidence is weak, sparse, stale, or contradictory.
- **Abstain**: the engine cannot responsibly identify a leading explanation or action.

The product must abstain when:

- Required data is missing or stale beyond the KPI contract.
- Sources disagree materially and the conflict cannot be resolved.
- History is too sparse for the selected statistical method.
- The movement is too small or noisy to support a useful conclusion.
- A causal question is asked without a causal identification strategy.
- The proposed action would exceed the user’s decision rights.
- A restricted field would be required to answer the question.

An abstention is a useful product outcome. It should explain what is missing and suggest the next data or clarification needed.

### 4.8 Persona-specific narratives

The same evidence should be rendered differently according to the user’s role, objective, and decision rights.

#### Executive persona

Needs a concise view of business impact, major drivers, risk, confidence, and decisions required.

Example format:

```text
Net revenue is down 8.4% this week, with an estimated impact of $420K.
The largest supported driver is lower volume in the North and West regions.
Confidence is medium because campaign data is delayed by one day.
Decision requested: confirm inventory and campaign delivery status before changing price or budget.
```

#### Business analyst persona

Needs the calculation, segments, source freshness, alternative hypotheses, methodology, assumptions, and drill-down paths.

Example sections:

- KPI definition and comparison window.
- Contribution waterfall.
- Segment and hierarchy breakdown.
- Data-quality and freshness status.
- Method used and limitations.
- Competing hypotheses.
- Suggested validation queries.

#### Operator or functional owner persona

Needs a specific action that is feasible within their authority, with an owner, timing, expected effect, and monitoring condition.

Example format:

```text
Action: validate stock availability for the 12 affected SKUs in the North region.
Owner: Regional Operations Lead.
Reason: availability decline explains 41% of the observed volume loss.
Expected effect: recover part of the weekly volume gap if stock-outs are confirmed.
Monitor: regional units sold and availability rate over the next 48 hours.
```

Personalization changes presentation, depth, action routing, and delivery channel. It must not change the underlying KPI value or evidence.

### 4.9 Recommendation and action design

Recommendations are created from a governed action catalog and business ontology. Each action includes:

- Supported driver.
- Controllable lever.
- Eligible owner or role.
- Decision rights required.
- Preconditions and constraints.
- Expected impact range.
- Confidence.
- Reversibility.
- Time to effect.
- Monitoring KPI.
- Stop or escalation condition.

The recommendation engine should prefer actions that are:

- Directly connected to a supported driver.
- Feasible under current constraints.
- Authorized for the recipient.
- Measurable after execution.
- Reversible when uncertainty is high.
- Consistent with compliance, pricing, brand, and operational policies.

The LLM may help phrase the recommendation, but the eligible lever, owner, constraints, and impact calculation should come from structured systems.

### 4.10 LLM and non-LLM responsibility split

| Capability | Primary implementation | Reason |
|---|---|---|
| KPI calculation | SQL, semantic layer, deterministic code | Numeric correctness and reproducibility |
| Data reconciliation | ETL/ELT, identity mapping, business rules | Consistent grain and definitions |
| Threshold checks | Deterministic rules | Explainability and governance |
| Anomaly detection | Statistics and traditional ML | Pattern detection with measurable behavior |
| Contribution analysis | SQL and analytical code | Traceable decomposition |
| Forecasting | Statistical or ML forecasting | Explicit uncertainty intervals |
| Causal analysis | Experimental or causal-inference methods | Appropriate causal claims |
| Context retrieval | Governed metadata, documents, and events | Controlled business context |
| User intent understanding | LLM with structured output | Flexible natural-language interaction |
| Evidence selection | Policy-constrained orchestration | Prevent unsupported claims |
| Narrative synthesis | LLM grounded in approved evidence | Readable, persona-specific communication |
| Recommendation wording | LLM plus action catalog | Practical language within constraints |
| Confidence score | Analytical and governance services | Independent of language generation |
| Access enforcement | Identity, policy, and query controls | Security cannot depend on prompting |
| Feedback classification | Rules and LLM-assisted labeling | Efficient feedback processing |

The model receives a structured evidence package, not unrestricted access to raw enterprise data. The package should include claim IDs, values, units, time windows, methods, source references, confidence factors, and permitted fields.

### 4.11 Evidence and lineage

Every generated insight should have an evidence panel containing:

- KPI definition and version.
- Comparison period and filter context.
- Source systems and last refresh time.
- Data-quality status.
- Analytical method used.
- Key calculations and contribution values.
- Confidence factors.
- Alternative hypotheses.
- Relevant business rules.
- Access scope applied.
- Query, job, or analysis identifiers.

Claims in the narrative should be linked to evidence IDs. This allows a user to move from a sentence such as “volume decline drove most of the change” to the underlying contribution table and source lineage.

### 4.12 Security, privacy, and auditability

Security must be enforced before analysis and narrative generation.

Required controls include:

- Single sign-on and role-based access control.
- Row-level filtering by region, customer, business unit, or account.
- Column-level masking for sensitive fields.
- Domain-level entitlement checks.
- Data minimization in model prompts.
- Prompt and response logging with sensitive-data controls.
- Tenant and environment isolation where applicable.
- Immutable audit records for insights, evidence, recommendations, and approvals.
- Retention and deletion policies.
- Human approval for high-impact or externally visible actions.

The engine should fail closed. If the system cannot verify that a user is entitled to see a field or segment, that information must not appear in the answer.

### 4.13 Feedback and learning loop

Users should be able to mark an insight as:

- Correct.
- Partially correct.
- Incorrect driver.
- Incorrect KPI definition.
- Not actionable.
- Missing context.
- Useful recommendation.
- Recommendation rejected due to constraints.

Feedback should capture optional structured corrections, such as the confirmed driver, actual outcome, action taken, and reason for rejection.

The learning loop can improve:

- Alert thresholds and prioritization.
- Driver ranking.
- Persona formatting.
- Action eligibility.
- Confidence calibration.
- Retrieval relevance.
- Data-quality rules.
- Method selection.

Changes should be versioned, evaluated against historical cases, and released through controlled governance. Directly training on unreviewed feedback can introduce bias or encode incorrect assumptions.

### 4.14 Runtime telemetry and economics

The product should record, per insight:

- End-to-end latency.
- Data-query latency.
- Analytical-service latency.
- Number of model calls.
- Input and output tokens.
- Model name and version.
- Cache hits and misses.
- Estimated cost.
- Confidence and abstention outcome.
- User feedback.
- Action acceptance and observed outcome.

Cost and latency controls include:

- Deterministic pre-processing before any LLM call.
- Caching repeated calculations and narratives.
- Retrieval of only relevant evidence.
- Small models for classification and routing.
- Larger models only for complex synthesis.
- Structured outputs to reduce retries.
- Batch analysis for scheduled alerts.
- Async processing for non-urgent insights.
- Token budgets by persona and workflow.
- Rate limits and fallback behavior.

### 4.15 Prototype user experience

The prototype should include four visible surfaces:

1. **KPI overview**
   - Ranked material movements.
   - Status, priority, confidence, and freshness.

2. **Insight detail**
   - Plain-language explanation.
   - Driver ranking.
   - Contribution chart or table.
   - Alternative hypotheses.
   - Evidence and lineage.
   - Data limitations.

3. **Action workspace**
   - Recommended action.
   - Owner and decision rights.
   - Expected impact.
   - Constraints.
   - Accept, edit, reject, assign, or monitor controls.

4. **Analyst and governance view**
   - KPI contract.
   - Source freshness.
   - Method selection.
   - Confidence factors.
   - Model and cost telemetry.
   - Feedback and evaluation history.

---

## 5. End-to-End Operating Flow

```text
1. Ingest source data and business context.
2. Validate freshness, quality, grain, and entitlements.
3. Resolve KPI definitions, calendar, hierarchy, and filters.
4. Calculate governed KPI observations.
5. Detect unusual or material movements.
6. Rank movements by business impact and urgency.
7. Select appropriate analytical methods.
8. Calculate contributions, forecasts, hypotheses, and uncertainty.
9. Retrieve only authorized business context.
10. Assemble an evidence package.
11. Generate a persona-specific narrative.
12. Map supported drivers to permitted actions and owners.
13. Present evidence, confidence, and limitations.
14. Capture user feedback and action outcomes.
15. Evaluate quality, drift, latency, and cost.
```

The workflow should support both proactive and reactive use cases:

- **Proactive**: “Revenue risk detected in two regions; review the explanation and recommended checks.”
- **Reactive**: “Why did conversion fall yesterday?”
- **Decision-oriented**: “What can the regional team do this week?”
- **Analyst-oriented**: “Show the evidence and assumptions behind this conclusion.”

---

## 6. Illustrative Scenarios

### Scenario A: Multi-factor revenue decline

The engine detects that net revenue fell materially. Contribution analysis shows that lower volume explains most of the decline, while increased discounting explains a smaller portion. Region-level analysis identifies two regions as the primary contributors. Marketing data is delayed, so marketing is retained as a competing hypothesis rather than presented as a confirmed cause.

The executive receives the impact and decision request. The analyst receives the contribution calculation and freshness warning. The operations owner receives a stock-availability validation action.

### Scenario B: Low-confidence movement

A newly launched product shows a sharp week-over-week decline, but there are only two comparable periods and the campaign system has incomplete records. The engine identifies the movement but abstains from naming a primary driver. It asks the user whether the comparison should be against launch cohorts, plan, or the prior week, and recommends validating tracking coverage.

### Scenario C: Role-based security

A regional manager asks why customer value declined. The manager is entitled to their region but not to customer-level data in another region. The engine calculates and displays only authorized aggregates. It does not reveal restricted customer names, even if those records would improve the explanation.

---

## 7. Recommended Technology Pattern

The technology choice should be adapted to the organization’s existing platform. A suitable implementation can be:

- **Platform-native**: configured within Databricks, Snowflake, Microsoft Fabric, Tableau, Qlik, Looker, or an equivalent environment.
- **Custom-built**: a dedicated service layer over existing data and BI systems.
- **Hybrid**: governed data and analytics remain in the existing platform while orchestration, evidence, persona rendering, and action workflows are custom-built.

The preferred pattern is hybrid because it preserves trusted enterprise data controls and allows the intelligence-to-action experience to evolve independently. Platform-native capabilities should be used for storage, SQL, lineage, identity integration, and governed semantic models where available. Custom services should be used for method orchestration, confidence handling, abstention, persona policies, recommendation workflows, and feedback loops.

The product should explicitly label each capability as:

- Native platform capability.
- Configured capability.
- Custom-built capability.
- Externally integrated capability.

This distinction supports realistic implementation planning and avoids presenting a prototype feature as an automatically available platform feature.

---

## 8. Definition of a Successful Product Outcome

The product is successful when a user can move from a material KPI movement to a defensible next step without requiring a separate manual investigation for every incident.

A successful insight is:

- Numerically correct.
- Based on a governed KPI definition.
- Fresh enough for the stated use case.
- Supported by traceable evidence.
- Clear about contribution versus causation.
- Personalized to the recipient.
- Explicit about uncertainty.
- Safe under access controls.
- Connected to a practical and authorized action.
- Measurable after the action is taken.

The defining product promise is therefore:

> **Turn trusted business data into explainable, uncertainty-aware decisions—at the moment a KPI movement requires action.**

