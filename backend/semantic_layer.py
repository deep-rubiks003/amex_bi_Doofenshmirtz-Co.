from dataclasses import dataclass
from typing import Dict, List


@dataclass
class KPIDefinition:
    name: str
    grain: str
    source_system: str
    formula: str
    drivers: List[str]
    materiality_threshold: float
    is_new_product: bool = False


KPI_DICTIONARY: Dict[str, KPIDefinition] = {
    "Revenue": KPIDefinition("Revenue", "daily", "Zomato Orders Lakehouse", "sum(net_order_value)", ["City", "Restaurant Segment", "Order Volume", "Average Order Value", "Discount Rate", "Delivery SLA"], 0.05),
    "Orders": KPIDefinition("Orders", "daily", "Zomato Orders Lakehouse", "count(distinct order_id)", ["City", "Cuisine", "Platform", "Marketing Channel"], 0.08),
    "Customer Acquisition Cost (CAC)": KPIDefinition("Customer Acquisition Cost (CAC)", "weekly", "Zomato Growth Warehouse", "marketing_spend / new_customers", ["Marketing Spend", "Conversion Rate", "City", "Campaign"], 0.10),
    "Delivery SLA": KPIDefinition("Delivery SLA", "daily", "Zomato Delivery Events", "orders_delivered_under_35_min / completed_orders", ["City", "Rain Flag", "Restaurant Prep Time", "Rider Supply", "Distance"], 0.05),
    "Active Users (Zomato Dining)": KPIDefinition("Active Users (Zomato Dining)", "daily", "Zomato Product Analytics", "count(distinct active_user_id)", ["City", "Acquisition Channel", "App Surface"], 0.15, True),
}


@dataclass
class Persona:
    name: str
    role_description: str
    allowed_regions: List[str]
    allowed_kpis: List[str]


ALL_CITIES = ["Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
PERSONAS = {
    "Chief Revenue Officer (CRO)": Persona("Chief Revenue Officer (CRO)", "Executive focused on marketplace growth, revenue, and customer economics.", ALL_CITIES, list(KPI_DICTIONARY)),
    "Data Analyst": Persona("Data Analyst", "Analyst responsible for validating KPI definitions, drivers, and source lineage.", ALL_CITIES, list(KPI_DICTIONARY)),
    "Regional Operations Manager": Persona("Regional Operations Manager", "City-level operator focused on delivery reliability and restaurant performance.", ["Bengaluru", "Mumbai", "Delhi NCR"], ["Revenue", "Orders", "Delivery SLA"]),
}
