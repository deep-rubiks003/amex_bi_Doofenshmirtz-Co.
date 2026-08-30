# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, Lucide React, FastAPI backend.

## Users

1. **Ops / Business Managers**: Need quick answers, operational actions, and metric sanity checks without digging through complicated SQL queries or low-level statistical engines.
2. **Data Analysts**: Require full lineage, methodology inspection, confidence intervals, SQL/Python execution trace, and ability to verify deterministic calculations.
3. **Executive / Leadership**: Need high-level executive summaries, revenue impact, strategic driver breakdowns, and cross-metric macro trends.

## Product Purpose

BusinessIntelligence.ai (The KPI Intelligence-to-Action Engine) transforms traditional static dashboards into an interactive, notebook-style analytics studio (reminiscent of Hex.tech and Querio.io). It watches business metrics, detects material anomalies, calculates deterministic root-cause drivers via non-LLM statistical engines, and generates persona-adapted narratives and recommended actions.

## Positioning

The LLM is strictly an orchestration and translation layer, never the source of quantitative truth. Every number, ranking, driver percentage, and confidence interval is computed deterministically by statistical/SQL models and displayed transparently in an interactive studio with full provenance and reproducible notebook cells.

## Operating Context

Modern business intelligence & data science teams exploring multi-source metrics (e.g. Dunder Mifflin / Evil Inc. operational KPIs). The studio features a 3-column layout:
1. **Left Navigation Rail & Catalog Explorer**: Data sources, tables, joins, knowledge bases, memory rules, and extensions.
2. **Center Reactive Notebook Canvas**: Interactive KPI summary cards, filter widgets, expandable code/SQL cells, rich data tables with pagination/sorting, and interactive time-series & breakdown charts.
3. **Right AI Insight Copilot**: Conversational self-serve reasoning thread showing multi-step agent actions ("Worked for 2m", "Ran month_filter_widget", LLM telemetry, tokens, latency, and interactive prompt suggestions).

## Capabilities and Constraints

- **Multi-Persona Entitlements & RLS**: Dynamic role-based data filtering and metric access based on selected persona.
- **Deterministic Analytics Engine**: Z-score anomaly detection, contribution analysis, and confidence scoring.
- **Conversational Exploration**: Natural language chat paired with live backend API (`http://localhost:8000`) and fallback resilience.
- **Interactive UI**: Collapsible notebook cells, toggleable metric filters, table search/pagination, copy-to-clipboard, export, and telemetry inspector.

## Brand Commitments

- **Aesthetic**: Hex / Querio-inspired high-craft studio aesthetic with clean typography, crisp borders, subtle dark/light contrast cards, syntax-highlighted code cells, and fluid micro-interactions.
