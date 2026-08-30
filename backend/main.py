from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import os

from semantic_layer import KPI_DICTIONARY, PERSONAS
from engine import analyze_kpi
from query_engine import answer_data_question
from llm_service import check_llm_health, generate_narrative
from storage import BUSINESS_CONTEXT, SOURCE_CATALOG, load_dataframes, save_action, save_feedback

app = FastAPI(title="KPI Intelligence API")

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

# Allow CORS for local Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load data into memory once
ALL_DATA = load_dataframes()

PERSONA_ALIASES = {
    "Executive": "Chief Revenue Officer (CRO)",
    "Analyst": "Data Analyst",
    "Ops Manager": "Regional Operations Manager",
}


def resolve_persona(name: str):
    return PERSONAS.get(PERSONA_ALIASES.get(name, name))


def to_jsonable(value):
    """Convert numpy scalar values produced by pandas into API-safe JSON."""
    if isinstance(value, dict):
        return {key: to_jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [to_jsonable(item) for item in value]
    if hasattr(value, "item"):
        return to_jsonable(value.item())
    if isinstance(value, float) and (value != value or value in (float("inf"), float("-inf"))):
        return None
    return value

class AnalysisRequest(BaseModel):
    persona_name: str
    api_key: Optional[str] = None


class LLMHealthRequest(BaseModel):
    test_message: str = "Reply with exactly: OK"


class FeedbackRequest(BaseModel):
    insight_id: str
    feedback_type: str
    note: str = ""


class ActionRequest(BaseModel):
    insight_id: str
    title: str
    owner: str = "Unassigned"
    status: str = "proposed"


class CopilotRequest(BaseModel):
    persona_name: str
    question: str

@app.get("/api/personas")
def get_personas():
    return [{"name": name, "role_description": resolve_persona(name).role_description} for name in PERSONA_ALIASES]


@app.get("/api/catalog/sources")
def get_catalog_sources():
    return SOURCE_CATALOG


@app.get("/api/catalog/context")
def get_catalog_context():
    return BUSINESS_CONTEXT


@app.get("/api/catalog/kpis")
def get_catalog_kpis():
    return [{"id": key, **vars(value)} for key, value in KPI_DICTIONARY.items()]


@app.get("/api/metrics")
def get_metrics(persona_name: str = "Executive"):
    persona = resolve_persona(persona_name)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    metrics = []
    for kpi_name in persona.allowed_kpis:
        insight = analyze_kpi(_authorized_frame(kpi_name, persona), KPI_DICTIONARY[kpi_name])
        metrics.append({"id": kpi_name, "label": kpi_name, **insight})
    return to_jsonable(metrics)


def _authorized_frame(kpi_name: str, persona):
    frame = ALL_DATA[kpi_name].copy()
    if "City" in frame.columns and "All" not in persona.allowed_regions:
        frame = frame[frame["City"].isin(persona.allowed_regions)]
    elif "Region" in frame.columns and "All" not in persona.allowed_regions:
        frame = frame[frame["Region"].isin(persona.allowed_regions)]
    return frame


@app.get("/api/insights")
def get_insights(persona_name: str = "Executive"):
    return get_metrics(persona_name)


@app.post("/api/llm/health")
def llm_health_endpoint(req: LLMHealthRequest):
    """Verify the server-side Google Gemini configuration with a minimal request."""
    return check_llm_health(req.test_message[:240])


@app.post("/api/copilot/query")
def copilot_query(req: CopilotRequest):
    persona = resolve_persona(req.persona_name)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    question = req.question.lower()
    insight = None
    if "what all data" in question or "what data" in question or "data sources" in question or "available data" in question:
        source_map = {"orders": "Revenue", "delivery": "Delivery SLA", "growth": "Customer Acquisition Cost (CAC)", "product": "Active Users (Zomato Dining)", "restaurants": "Restaurants"}
        inventory = []
        for source in SOURCE_CATALOG:
            frame = ALL_DATA[source_map[source["id"]]]
            date_col = "Date"
            inventory.append({"source": source["name"], "records": len(frame), "date_range": f"{frame[date_col].min().date()} to {frame[date_col].max().date()}", "grain": source["grain"], "refresh": source["refresh"], "fields": list(frame.columns), "linked_kpis": source["lineage"]})
        insight = {"status": "success", "kpi_name": "Data Inventory", "anomaly_detected": False, "current_value": len(inventory), "past_value": None, "variance_pct": 0, "z_score": None, "confidence": "High", "confidence_reason": "Inventory was read from the live SQLite source catalog and loaded source tables.", "data_inventory": inventory}
        kpi_name = "Data Inventory"
    elif ("worst city" in question or "lowest city" in question or "underperforming city" in question) and "revenue" in question:
        revenue_frame = _authorized_frame("Revenue", persona)
        latest_date = revenue_frame["Date"].max()
        window_start = latest_date - __import__("pandas").Timedelta(days=29)
        recent = revenue_frame[revenue_frame["Date"] >= window_start]
        city_revenue = recent.groupby("City", as_index=False).agg(
            revenue=("Revenue", "sum"),
            orders=("Orders", "sum"),
        ).sort_values("revenue")
        total_revenue = city_revenue["revenue"].sum()
        records = [
            {"city": row["City"], "revenue": round(float(row["revenue"]), 2), "orders": int(row["orders"]), "share_of_revenue": round(float(row["revenue"] / total_revenue), 4) if total_revenue else 0}
            for _, row in city_revenue.iterrows()
        ]
        lowest_share = records[0]["share_of_revenue"] if records else 0
        insight = {"status": "success", "kpi_name": "Revenue by City", "anomaly_detected": False, "current_value": round(float(total_revenue), 2), "past_value": None, "variance_pct": 0, "z_score": None, "confidence": "High", "confidence_reason": "Revenue was deterministically aggregated by city from the authorized order records for the latest 30-day window.", "requested_records": records, "lookup_type": "city_revenue", "date_range": f"{window_start.date()} to {latest_date.date()}", "top_drivers": [{"driver": "City", "value": records[0]["city"], "impact": records[0]["revenue"], "sub_drivers": f"Lowest revenue over the latest 30 days ({lowest_share:.1%} of total)"}] if records else []}
        kpi_name = "Revenue by City"
    elif ("churn" in question or "churned" in question) and ("restaurant" in question or "rating" in question):
        restaurant_frame = _authorized_frame("Restaurants", persona)
        churned = restaurant_frame[restaurant_frame["Churned"] == 1].sort_values(["Avg Rating", "Date"]).head(20)
        records = churned[["Restaurant Name", "Restaurant ID", "City", "Restaurant Segment", "Avg Rating", "Date", "Churn Reason"]].rename(columns={"Restaurant Name": "restaurant", "Restaurant ID": "restaurant_id", "City": "city", "Restaurant Segment": "segment", "Avg Rating": "average_rating", "Date": "churn_snapshot", "Churn Reason": "reason"}).to_dict(orient="records")
        insight = {"status": "success", "kpi_name": "Churned Restaurants", "anomaly_detected": True, "current_value": len(records), "past_value": None, "variance_pct": 0, "z_score": None, "confidence": "High", "confidence_reason": "Restaurant partner records contain restaurant-level churn and rating fields.", "requested_records": records, "top_drivers": [{"driver": "Restaurant partners", "value": row["restaurant"], "impact": row["average_rating"], "sub_drivers": f"{row['city']} · {row['reason']} · snapshot {row['churn_snapshot']}"} for row in records[:5]]}
        kpi_name = "Churned Restaurants"
    elif any(term in question for term in (" by ", "show me", "list", "which", "how many", "average", "total", "highest", "lowest", "worst", "best", "break down", "breakdown")) or any(city.lower() in question for city in ("bengaluru", "delhi ncr", "mumbai", "hyderabad", "chennai", "pune", "kolkata", "ahmedabad")):
        insight = answer_data_question(req.question, lambda name: ALL_DATA[name], lambda name: _authorized_frame(name, persona))
        if insight:
            kpi_name = insight["kpi_name"]
        else:
            kpi_name = "Revenue"
    elif "delivery" in question or "sla" in question or "late" in question:
        kpi_name = "Delivery SLA"
    elif "cac" in question or "acquisition" in question or "marketing" in question:
        kpi_name = "Customer Acquisition Cost (CAC)"
    elif "active user" in question or "engagement" in question or "app" in question:
        kpi_name = "Active Users (Zomato Dining)"
    elif "order" in question:
        kpi_name = "Orders"
    else:
        kpi_name = "Revenue"
    if insight is None and kpi_name not in ("Churned Restaurants", "Data Inventory", "Revenue by City"):
        insight = analyze_kpi(_authorized_frame(kpi_name, persona), KPI_DICTIONARY[kpi_name])
    insight["user_question"] = req.question
    llm_res = generate_narrative(insight, persona, os.getenv("GEMINI_API_KEY"))
    return to_jsonable({"kpi": kpi_name, "deterministic_insight": insight, "narrative": llm_res["narrative"], "telemetry": llm_res["telemetry"]})

@app.get("/api/kpis")
def get_kpis(persona_name: str):
    persona = resolve_persona(persona_name)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    
    kpis = []
    for kpi_name in persona.allowed_kpis:
        kpi_def = KPI_DICTIONARY[kpi_name]
        kpis.append({
            "name": kpi_def.name,
            "grain": kpi_def.grain,
            "source_system": kpi_def.source_system
        })
    return kpis

@app.get("/api/kpi_data/{kpi_name}")
def get_kpi_data(kpi_name: str, persona_name: str):
    if kpi_name not in ALL_DATA:
        raise HTTPException(status_code=404, detail="KPI not found")
    persona = resolve_persona(persona_name)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    df = _authorized_frame(kpi_name, persona)
        
    # Convert dates to string for JSON serialization
    df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')
    # Replace NaNs with None for JSON
    df = df.replace({float('nan'): None})
    
    return json.loads(df.to_json(orient='records'))

@app.post("/api/analyze/{kpi_name}")
def analyze_endpoint(kpi_name: str, req: AnalysisRequest):
    if kpi_name not in ALL_DATA:
        raise HTTPException(status_code=404, detail="KPI data not found")
    persona = resolve_persona(req.persona_name)
    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")
    kpi_def = KPI_DICTIONARY[kpi_name]
    df = _authorized_frame(kpi_name, persona)
    
    # Row Level Security
    if "Region" in df.columns:
        df = df[df['Region'].isin(persona.allowed_regions)]
        
    # Deterministic Engine
    insight = analyze_kpi(df, kpi_def)
    
    if insight['status'] == 'error':
        raise HTTPException(status_code=500, detail=insight['message'])
        
    # LLM Synthesis
    llm_res = generate_narrative(insight, persona, req.api_key or os.getenv("GEMINI_API_KEY"))
    
    return to_jsonable({
        "deterministic_insight": insight,
        "narrative": llm_res['narrative'],
        "telemetry": llm_res['telemetry']
    })


@app.post("/api/feedback")
def create_feedback(req: FeedbackRequest):
    return save_feedback(req.model_dump())


@app.post("/api/actions")
def create_action(req: ActionRequest):
    return save_action(req.model_dump())
