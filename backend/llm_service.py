import os
import time
import requests
from typing import Any, Dict

GEMINI_MODEL = "gemini-3.6-flash"
GEMINI_ENDPOINT = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


def check_llm_health(test_message: str = "Reply with exactly: OK") -> Dict[str, Any]:
    """Run a tiny authenticated request to verify the configured LLM path."""
    start_time = time.time()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return {"ok": False, "status": "not_configured", "message": "GEMINI_API_KEY is not configured on the backend.", "model": GEMINI_MODEL, "latency_ms": round((time.time() - start_time) * 1000)}
    try:
        response = requests.post(GEMINI_ENDPOINT, headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, json={"contents": [{"role": "user", "parts": [{"text": test_message}]}], "generationConfig": {"maxOutputTokens": 20}}, timeout=30)
        response.raise_for_status()
        data = response.json()
        reply = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        if not reply:
            raise ValueError("The provider returned no text response.")
        usage = data.get("usageMetadata", {})
        return {"ok": True, "status": "healthy", "message": reply.strip(), "model": GEMINI_MODEL, "latency_ms": round((time.time() - start_time) * 1000), "tokens": usage.get("totalTokenCount")}
    except requests.HTTPError as error:
        detail = "Authentication failed. Set GEMINI_API_KEY in the same terminal before starting FastAPI." if error.response is not None and error.response.status_code in (400, 401, 403) else (error.response.text[:240] if error.response is not None else str(error))
        return {"ok": False, "status": "provider_error", "message": detail, "model": GEMINI_MODEL, "latency_ms": round((time.time() - start_time) * 1000)}
    except requests.Timeout:
        return {"ok": False, "status": "timeout", "message": "Google Gemini did not respond before the timeout. Try again or reduce the request size.", "model": GEMINI_MODEL, "latency_ms": round((time.time() - start_time) * 1000)}
    except Exception as error:
        return {"ok": False, "status": "connection_error", "message": str(error), "model": GEMINI_MODEL, "latency_ms": round((time.time() - start_time) * 1000)}


def _deterministic_fallback(insight: Dict[str, Any], persona: Any) -> str:
    """Render only supplied analytical evidence when the LLM is unavailable."""
    kpi = insight.get("kpi_name", "KPI")
    confidence = insight.get("confidence", "Unknown")
    variance = insight.get("variance_pct")
    records = insight.get("requested_records", [])
    inventory = insight.get("data_inventory", [])
    if inventory:
        rows = [
            "| Source | Records | Date range | Grain | Refresh | Linked KPIs |",
            "|---|---:|---|---|---|---|",
        ]
        for item in inventory:
            linked_kpis = ", ".join(item.get("linked_kpis", [])) or "—"
            rows.append(
                f"| {item.get('source', 'Unknown')} | {item.get('records', '—'):,} | "
                f"{item.get('date_range', '—')} | {item.get('grain', '—')} | "
                f"{item.get('refresh', '—')} | {linked_kpis} |"
            )
        field_lines = []
        for item in inventory:
            fields = ", ".join(f"`{field}`" for field in item.get("fields", []))
            field_lines.append(f"- **{item.get('source', 'Source')}:** {fields}")
        return (
            "### Answer\n"
            f"The live Zomato demo dataset contains **{len(inventory)} connected sources** "
            "covering orders, delivery, growth, product usage, and restaurant partners.\n\n"
            "### Evidence\n"
            + "\n".join(rows)
            + "\n\n**Available fields by source**\n"
            + "\n".join(field_lines)
            + "\n\n### Confidence and limitations\n"
            f"**Confidence:** {confidence}. {insight.get('confidence_reason', '')}\n\n"
            "This is synthetic demo data, not live Zomato production data. Record counts and freshness "
            "are read from the local SQLite source tables.\n\n"
            "### Recommended next step\n"
            "Ask about a specific KPI, city, date range, source, or field to run a governed analysis."
        )
    if records:
        if insight.get("lookup_type") == "generic_table":
            if insight.get("dimension"):
                rows = [f"| {insight['dimension']} | {insight['metric']} ({insight['aggregation']}) |", "|---|---:|"]
                rows.extend(f"| {row.get('dimension', 'Unknown')} | {row.get('value', '—'):,} |" for row in records)
            else:
                rows = ["| Metric | Value |", "|---|---:|", f"| {insight.get('metric', 'Metric')} | {records[0].get('value', '—'):,} |"]
            return f"### Answer\nHere is the requested **{insight.get('metric', 'data')}** result from **{insight.get('source', 'the authorized dataset')}**.\n\n### Evidence\nDate range: **{insight.get('date_range', 'available history')}**\n\n{chr(10).join(rows)}\n\n### Confidence and limitations\n**Confidence:** {confidence}. {insight.get('confidence_reason', '')}\n\n### Recommended next step\nAsk for a different city, dimension, date range, or metric to refine this analysis."
        if insight.get("lookup_type") == "city_revenue":
            rows = ["| City | Revenue | Orders | Share of revenue |", "|---|---:|---:|---:|"]
            rows.extend(
                f"| {row.get('city', 'Unknown')} | ₹{row.get('revenue', 0):,.2f} | {row.get('orders', 0):,} | {row.get('share_of_revenue', 0):.1%} |"
                for row in records
            )
            lowest = records[0]
            return f"### Answer\n**{lowest.get('city', 'Unknown')}** is the lowest-revenue city in the latest {insight.get('date_range', 'available')} window.\n\n### Evidence\n{chr(10).join(rows)}\n\n### Confidence and limitations\n**Confidence:** {confidence}. {insight.get('confidence_reason', '')}\n\nThe ranking is an association based on reported revenue, not a causal explanation for why the city is underperforming.\n\n### Recommended next step\nReview {lowest.get('city', 'the lowest-ranked city')} by cuisine, order volume, discounting, and delivery SLA before choosing an intervention."
        rows = ["| Restaurant | City | Average rating | Churn reason | Snapshot |", "|---|---|---:|---|---|"]
        rows.extend(f"| {row.get('restaurant', 'Unknown')} | {row.get('city', 'Unknown')} | {row.get('average_rating', '—')} | {row.get('reason', '—')} | {row.get('churn_snapshot', '—')} |" for row in records)
        return f"### Answer\nFound **{len(records)}** churned restaurant records in the authorized dataset.\n\n### Evidence\n{chr(10).join(rows)}\n\n### Confidence and limitations\n**Confidence:** {confidence}. {insight.get('confidence_reason', '')}\n\n### Recommended next step\nReview the listed partners with the Restaurant Success Lead and compare churn reason with rating and order volume."
    if confidence == "Low":
        return f"### Answer\nThe engine detected a possible movement in **{kpi}**, but it is abstaining from a definitive explanation.\n\n### Evidence\n- The deterministic analysis does not have enough reliable evidence to rank a root cause.\n\n### Confidence and limitations\n**Confidence:** Low. {insight.get('confidence_reason', 'The available evidence is not reliable enough for a conclusion.')}\n\n### Recommended next step\nValidate source freshness and provide a comparison window with sufficient history."
    driver_text = "\n".join(f"- **{driver.get('driver', 'Driver')} — {driver.get('value', 'segment')}**: {driver.get('sub_drivers', '')} ({driver.get('impact', 'impact unavailable')})" for driver in insight.get("top_drivers", []))
    if not driver_text:
        driver_text = "- No supported driver was identified from the available deterministic analysis."
    variance_text = f"{variance:.1%}" if isinstance(variance, (int, float)) else "an unquantified change"
    return f"### Answer\n**{kpi}** moved by {variance_text} versus its governed baseline.\n\n### Evidence\n{driver_text}\n\n### Confidence and limitations\n**Confidence:** {confidence}. {insight.get('confidence_reason', '')}\n\n### Recommended next step\nValidate the supported driver → operational review → confirm the cause before taking an irreversible action → impact not estimated → {persona.name} → monitor {kpi} in the next reporting period."


def generate_narrative(insight: Dict[str, Any], persona: Any, api_key: str = None) -> Dict[str, Any]:
    start_time = time.time()
    prompt = f"""You are BusinessIntelligence.ai, a governed KPI intelligence copilot for Zomato Marketplace Intelligence.

Audience: {persona.name} — {persona.role_description}
User question: {insight.get('user_question', 'Summarize the latest material movement.')}

Evidence package, calculated outside the model:
{insight}

Rules:
- Use only facts and numbers present in the evidence package.
- Never invent a number, city, cause, source, or business event.
- If the evidence package contains `requested_records`, answer the lookup directly and format those records as a readable Markdown table.
- Contribution is not causation. Say 'contributed to' unless causal evidence is explicitly provided.
- If confidence is Low or the evidence is sparse, missing, or contradictory, abstain from a definitive explanation.
- Keep the answer concise and useful for the audience.

Return valid Markdown with exactly these sections:
### Answer
One or two sentences directly answering the user.

### Evidence
- List the strongest supported findings.

### Confidence and limitations
State confidence and the supplied reason.

### Recommended next step
Use: Driver → Lever → Action → Expected impact → Owner → Monitoring plan.
If no action is supported, say so clearly.
"""
    narrative = ""
    token_count = 0
    used_llm = False
    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if api_key and api_key.strip() and api_key != "MOCK":
        try:
            response = requests.post(GEMINI_ENDPOINT, headers={"x-goog-api-key": api_key, "Content-Type": "application/json"}, json={"systemInstruction": {"parts": [{"text": "You produce grounded, structured Markdown for a business analytics application."}]}, "contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2, "maxOutputTokens": 500}}, timeout=45)
            response.raise_for_status()
            data = response.json()
            narrative = data["candidates"][0]["content"]["parts"][0]["text"]
            token_count = data.get("usageMetadata", {}).get("totalTokenCount", len(prompt.split()) + len(narrative.split()))
            used_llm = True
        except Exception:
            narrative = ""
    if not used_llm:
        token_count = 0
        narrative = _deterministic_fallback(insight, persona)
    return {"narrative": narrative, "telemetry": {"used_llm": used_llm, "latency_seconds": round(time.time() - start_time, 2), "estimated_tokens": token_count}}
