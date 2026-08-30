"""Safe, deterministic natural-language queries over the demo source tables.

The language model may narrate the result, but this module owns source selection,
filters, aggregation, ranking, and all numeric calculations.
"""

import re
from typing import Any, Callable, Dict

import pandas as pd


CITY_NAMES = ["Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]


def _source_for(question: str) -> str:
    if any(word in question for word in ("churn", "restaurant", "partner", "rating", "menu availability")):
        return "Restaurants"
    if any(word in question for word in ("delivery", "sla", "late", "rain", "prep time", "rider")):
        return "Delivery SLA"
    if any(word in question for word in ("cac", "acquisition", "campaign", "marketing", "impressions", "clicks")):
        return "Customer Acquisition Cost (CAC)"
    if any(word in question for word in ("active user", "session", "search", "engagement", "platform")):
        return "Active Users (Zomato Dining)"
    if any(word in question for word in ("order", "revenue", "discount", "cuisine", "gross", "net order")):
        return "Revenue"
    return "Revenue"


def _metric(source: str, question: str, columns) -> str:
    choices = {
        "Revenue": [("revenue", "Revenue"), ("net order value", "Net Order Value"), ("discount", "Discount Amount"), ("gross order", "Gross Order Value"), ("delivery fee", "Delivery Fee"), ("order", "Orders"), ("rating", "Customer Rating")],
        "Restaurants": [("churn", "Churned"), ("rating", "Avg Rating"), ("menu availability", "Menu Availability Rate"), ("onboard", "New Onboarded")],
        "Delivery SLA": [("delivery sla", "Delivery SLA"), ("under 35", "Under 35 Min"), ("delivery minute", "Delivery Minutes"), ("prep", "Restaurant Prep Time"), ("rider wait", "Rider Wait Time")],
        "Customer Acquisition Cost (CAC)": [("cac", "Customer Acquisition Cost (CAC)"), ("acquisition cost", "Customer Acquisition Cost (CAC)"), ("spend", "Marketing Spend"), ("new customer", "New Customers"), ("conversion", "Conversion Rate")],
        "Active Users (Zomato Dining)": [("active user", "Active Users (Zomato Dining)"), ("repeat", "Repeat Users"), ("session", "Sessions"), ("search", "Searches")],
    }
    for phrase, column in choices.get(source, []):
        if phrase in question and column in columns:
            return column
    numeric = [column for column in columns if column not in ("Date", "Order Date", "Week")]
    return numeric[0] if numeric else columns[0]


def _dimension(question: str, columns) -> str | None:
    for phrase, column in (("city", "City"), ("cuisine", "Cuisine"), ("segment", "Restaurant Segment"), ("platform", "Platform"), ("channel", "Marketing Channel"), ("campaign", "Campaign"), ("reason", "Churn Reason")):
        if phrase in question and column in columns:
            return column
    return None


def _aggregation(question: str, metric: str) -> str:
    if any(word in question for word in ("average", "avg", "mean")):
        return "mean"
    if any(word in question for word in ("count", "number of", "how many")):
        return "sum" if metric == "Churned" else "count"
    return "sum" if metric in ("Revenue", "Orders", "Gross Order Value", "Net Order Value", "Discount Amount", "Delivery Fee", "Marketing Spend", "New Customers", "Sessions", "Searches", "Churned", "Under 35 Min") else "mean"


def answer_data_question(question: str, frame_loader: Callable[[str], pd.DataFrame], allowed_frame: Callable[[str], pd.DataFrame]) -> Dict[str, Any] | None:
    """Return a deterministic table for a broad class of data questions."""
    normalized = question.lower().strip()
    source = _source_for(normalized)
    frame = allowed_frame(source)
    if frame.empty:
        return None

    metric = _metric(source, normalized, frame.columns)
    dimension = _dimension(normalized, frame.columns)
    for city in CITY_NAMES:
        if city.lower() in normalized and "City" in frame.columns:
            frame = frame[frame["City"].str.lower() == city.lower()]

    latest = frame["Date"].max()
    if any(word in normalized for word in ("latest", "current", "recent", "today")):
        frame = frame[frame["Date"] >= latest - pd.Timedelta(days=29)]
        date_range = f"{(latest - pd.Timedelta(days=29)).date()} to {latest.date()}"
    else:
        date_range = f"{frame['Date'].min().date()} to {latest.date()}"

    agg = _aggregation(normalized, metric)
    if dimension:
        if agg == "count":
            grouped = frame.groupby(dimension, as_index=False)[metric].count()
        else:
            grouped = frame.groupby(dimension, as_index=False)[metric].agg(agg)
        grouped = grouped.rename(columns={metric: "value"})
        descending = any(word in normalized for word in ("highest", "best", "top", "maximum", "max"))
        if any(word in normalized for word in ("worst", "lowest", "bottom", "minimum", "min")):
            descending = False
        grouped = grouped.sort_values("value", ascending=not descending).head(20)
        records = [{"dimension": str(row[dimension]), "value": round(float(row["value"]), 4) if pd.notna(row["value"]) else None} for _, row in grouped.iterrows()]
        title = f"{metric} by {dimension}"
    else:
        value = frame[metric].count() if agg == "count" else getattr(frame[metric], agg)()
        records = [{"metric": metric, "value": round(float(value), 4) if pd.notna(value) else None}]
        title = metric

    if not records:
        return None
    return {
        "status": "success", "kpi_name": title, "lookup_type": "generic_table", "source": source,
        "metric": metric, "aggregation": agg, "dimension": dimension, "date_range": date_range,
        "current_value": records[0]["value"], "past_value": None, "variance_pct": 0,
        "z_score": None, "anomaly_detected": False, "confidence": "High",
        "confidence_reason": f"Deterministic {agg} aggregation of {metric} from the authorized {source} source.",
        "requested_records": records,
    }
