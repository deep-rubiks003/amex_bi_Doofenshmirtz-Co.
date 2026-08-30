# WHAT.md — BusinessIntelligence.ai Prototype Spec

> Purpose of this file: single source of truth to hand to Claude (or any builder) when starting prototype development. Combines the official challenge brief (Track 3), the design concepts already agreed on, and the PRD. Nothing here is final — where the brief allows freedom, this file states the choice we're making and why.

---

## 1. Context

Accenture Innovation Challenge 2026, Round 2 (Prototype Development), **Problem Track 3: BusinessIntelligence.ai**.

Round 1 concept: a KPI storytelling engine that explains what changed in a business metric, identifies likely root causes, and recommends next steps in plain language.

Round 2 ask: design a fuller solution and build a **working prototype** demonstrating the core mechanism, even on limited/simulated data. No access to a real company's proprietary data is expected — reasonable assumptions are fine, state them clearly.

**Deliverables required by the brief:**
1. Business Proposal — problem framing, solution design, target users, business case, impact, phased roadmap, key risks + mitigations.
2. Working Prototype — functional demo of the core mechanism. Does not need to be production-grade; a proof-of-concept on illustrative/sample data is expected and encouraged.
3. Public GitHub repository, including a prototype demo video and a README.

---

## 2. Product framing

**Name:** BusinessIntelligence.ai — "KPI Intelligence-to-Action Engine"

**One-line goal:** Continuously watch a small set of business metrics, detect movements that actually matter, explain *why* using real data (never a guess), and tell different people what to do about it, in language suited to who's asking.

**The 8 things the engine must do (from the brief, verbatim intent):**
1. Detect and prioritize material KPI movements (not noise).
2. Reconcile data and business context across heterogeneous sources.
3. Identify and rank explanatory drivers using appropriate analytical methods.
4. Generate persona-specific narratives supported by traceable evidence.
5. Communicate uncertainty and abstain when evidence is insufficient or contradictory.
6. Recommend practical actions grounded in business levers, constraints, and decision rights.
7. Learn from analyst and business-user feedback.
8. Operate within realistic security, cost, latency, and scalability constraints.

---

## 3. The non-negotiable design principle

**The LLM is never the source of quantitative truth.** Every number, cause, ranking, or confidence score must come from deterministic logic, SQL, statistics, traditional ML, or causal inference — not from the LLM "figuring it out." The LLM's job is orchestration, narrative generation, and persona-adapted explanation of findings it is handed, not computation of those findings.

This must be **visibly demonstrated** in the prototype (not just claimed) via an explicit LLM-vs-non-LLM breakdown in the code/architecture and in the demo.

### Mapping onto the user journey (this is the core mechanism to prototype)

| Step | What happens | Who does it |
|---|---|---|
| 1. Detection | KPI crosses a threshold / deviates from expected range | **Non-LLM** — statistics/SQL (control limits, z-scores, forecast-vs-actual variance) |
| 2. Prioritization | Multiple KPIs move at once; rank which deserve attention | **Non-LLM** — rules/scoring engine (business impact × statistical confidence). LLM may summarize the rank, never compute it |
| 3. Driver analysis | Decompose the movement into contributing factors | **Non-LLM** — contribution analysis / causal inference / statistical decomposition, with confidence intervals |
| 4. Evidence retrieval | Pull the specific data, time windows, source tables backing each driver | **Non-LLM retrieval**, LLM may help interpret a follow-up question into a query (orchestration) |
| 5. Narrative generation | Turn structured findings into plain language, persona-adapted | **LLM's real job** — translation and audience-adaptation only |
| 6. Uncertainty handling | Decide whether to abstain / ask for clarification | **Hybrid** — abstain threshold is a deterministic rule; the LLM only phrases the caveat, constrained to what the numbers support |
| 7. Action recommendation | Suggest a lever to pull | **Hybrid** — the menu of driver → lever → action mappings is predefined business rules; LLM selects/phrases the most relevant one for the persona |
| 8. Feedback loop | User accepts/overrides a recommendation | **Non-LLM logging** + pipeline signal; LLM may help categorize free-text feedback |

**Anti-pattern to avoid at all costs:** LLM inventing a number, a cause, or a fact it wasn't explicitly handed by the deterministic layer.

---

## 4. Real-world complexities we're choosing to address

(Brief lists more than this — these are the ones selected as in-scope for the prototype; others may be mentioned in the proposal as future work but don't need to be built.)

- Multiple drivers tangled together (price, volume, mix, marketing, seasonality, competition, external events).
- Data sources refresh at different times and different granularities.
- KPI definitions aren't consistent across teams/systems.
- Materiality is judged on both statistical significance and business impact, not either alone.
- Cost/latency/token economics of using LLMs at all.

Explicitly **out of scope** for the prototype (brief mentions these but we're not building them): full governed ontology/knowledge graph, model/data drift monitoring, row/column/domain-level security beyond one illustrative scenario.

---

## 5. Personas (from PRD)

| Persona | Goal | Pain point being solved | What they receive |
|---|---|---|---|
| **Ops / Business Manager** | Know quickly what changed and what to do | No time to dig through dashboards; needs an action, not a chart | Action-first, plain-language card via dashboard/Slack |
| **Data Analyst** | Verify and dig deeper into a flagged movement | Spends hours manually confirming/refuting a hunch | Full evidence trail: methodology, confidence intervals, source links |
| **Executive / Leadership** | Understand business impact at a glance across many KPIs | Gets either raw dashboards or vague summaries | Concise, decision-relevant business-impact summary |

At least **2 personas must receive different narratives/actions from the same underlying event** — this is a hard minimum-prototype requirement.

---

## 6. Minimum prototype checklist (hard requirements from the brief)

The prototype **must** demonstrate all of the following. Treat this as the acceptance checklist:

- [ ] **3–5 connected KPIs** across **2–3 data sources** with different grains/refresh cadences.
- [ ] A lightweight **KPI/semantic contract**: definitions, calculation logic, drivers, thresholds, lineage, access restrictions.
- [ ] **At least 2 personas** receiving different insight narratives or recommended actions from the *same* underlying event.
- [ ] **One multi-factor KPI movement** with known or simulated underlying drivers (no single dominant cause).
- [ ] **One low-confidence scenario** where the engine explicitly requests clarification or abstains.
- [ ] **One sparse-history / newly-launched KPI** scenario.
- [ ] **One role-based security or entitlement scenario** (a persona is denied access to something).
- [ ] **Evidence** shown per insight: source freshness, analytical method used, contribution %, confidence, lineage.
- [ ] A **clear breakdown of LLM vs. non-LLM processing** — visible in the demo, not just the code.
- [ ] **Runtime telemetry**: latency, number of model calls, token usage, estimated cost per insight.

---

## 7. North Star Metric

**% of surfaced KPI alerts that a persona explicitly acts on or dismisses (vs. ignores).**
Baseline: N/A (new capability). Target: 70%+ during a pilot. Timeframe: 3-month pilot after prototype demo.
Rationale: proxy for trust — people acting on or consciously dismissing alerts signals the explanations are credible enough to change behavior, not just added noise.

---

## 8. Solutioning areas available (pick a hybrid combination, don't need all)

- Anomaly detection, contribution analysis, forecasting, causal inference, business-rule reasoning.
- Governed KPI semantics, metadata, lineage, business rules, ontology/knowledge graphs (lightweight version only).
- LLM-assisted intent understanding, orchestration, narrative synthesis, contextual retrieval.
- Proactive alerts, conversational analysis, augmented dashboards/decision workspaces.
- Confidence scoring, evidence citation, alternative hypotheses, abstention mechanisms.
- Action recommendations structured as: **driver → controllable lever → action → expected impact → owner → confidence → monitoring plan**.
- Human feedback, expert validation, correction workflows, learning loops.
- Platform: open to Databricks, Snowflake, Microsoft Fabric, Tableau, Qlik, Looker, or fully custom/hybrid. **Decision: build custom/lightweight for the prototype** (no dependency on a specific enterprise platform) — distinguish native vs. configured vs. custom-built vs. externally-integrated capabilities in the writeup.

---

## 9. Architecture components to build (maps to PRD Section 9)

### a. Detection & Prioritization Engine
- Ingest 3–5 KPIs from 2–3 simulated sources with different refresh cadences.
- Statistical materiality check (control limits / forecast-vs-actual variance) — deterministic, no LLM.
- Business-impact scoring engine to rank simultaneous movements.
- Edge cases to handle: sparse-history KPI with no reliable baseline; two KPIs moving with conflicting signals.

### b. Driver Analysis & Evidence Engine
- Contribution analysis / causal decomposition across known driver dimensions (price, volume, mix, marketing, seasonality, etc.).
- Evidence retrieval attaching source table, freshness timestamp, and lineage to every driver.
- Edge cases: contradictory evidence across sources (must be surfaced as a labeled conflict, not silently resolved); multi-factor movement with no single dominant cause (must show relative contribution).

### c. LLM Narrative & Persona Layer
- Persona toggle rendering the same event differently.
- Visible confidence indicator on every narrative — never a bare score with no context.
- LLM prompted only with structured, pre-computed findings — never asked to compute or invent values.
- Abstention rule: if confidence < threshold or methods disagree, LLM phrases a caveat / asks a clarifying question instead of asserting a cause.
- Edge cases: low-confidence scenario triggers abstention; LLM call failure falls back to raw structured findings (never a broken response).

### d. Access, Feedback & Telemetry
- Role-based access scenario: at least one KPI or data slice restricted by persona/role.
- Feedback capture on every recommendation, logged as a structured signal (not just free text).
- Runtime telemetry: latency, number of model calls, token usage, estimated cost per insight.
- Edge case: a persona without access to a driver's underlying data requests it — decline gracefully, log the attempt.

---

## 10. Action recommendation structure (use this exact shape)

```
driver → controllable lever → action → expected impact → owner → confidence → monitoring plan
```
Example: `EU pricing change → discount policy → review regional discount tiers → est. +2–3% margin recovery → Regional Pricing Owner → 78% confidence → track weekly margin for 4 weeks`

---

## 11. Build priority order (for the prototype, not the full pilot roadmap)

1. Deterministic core: detection + prioritization + driver analysis on 3–5 KPIs (prove this works *before* adding any LLM).
2. LLM narrative layer for one persona + visible confidence indicator.
3. Second persona view + full evidence trail.
4. Abstention / low-confidence handling.
5. Role-based access scenario.
6. Feedback loop + runtime telemetry dashboard.

This order matters: the deterministic backbone is the actual engineering substance being judged; the LLM layer is comparatively quick to bolt on once findings are structured correctly.

---

## 12. Assumptions to state explicitly in the proposal (brief expects this)

- What counts as "material" (thresholds used for statistical + business significance).
- Data source structure and refresh cadence for each simulated source.
- Confidence-score methodology and the abstention threshold value.
- Which LLM/model is used, and rough token/cost assumptions per insight.
- Regulatory/security posture assumed for the access-control scenario (if applicable to the domain chosen).

---

## 13. Reference assets already produced

- `BusinessIntelligence_PRD.docx` — full PRD using the Doremon Den template, all 14 sections filled, includes the 8-step LLM/non-LLM pipeline diagram and persona fan-out.
- `Round2.pdf` — original challenge brief (all 4 tracks; Track 3 is the relevant one, Track 1/2/4 included for reference only, not in scope).

---

## 14. Definition of done for the prototype demo

The demo video/walkthrough should visibly show, in this order:
1. A KPI movement being detected and prioritized (numbers on screen, no LLM involved yet).
2. The driver breakdown with confidence intervals (still no LLM).
3. The same event rendered as two different persona narratives side-by-side.
4. One abstention/low-confidence moment where the system says "not sure" instead of guessing.
5. One role-based access denial.
6. The LLM-vs-non-LLM breakdown made explicit on screen (e.g., a small badge or log line per step showing which engine produced it).
7. The telemetry panel — latency, model calls, tokens, estimated cost for that run.
