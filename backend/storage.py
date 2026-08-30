"""Small SQLite-backed source and workflow store for the prototype."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from data_generator import load_all_mock_data

DB_PATH = Path(__file__).with_name("kpi_studio.sqlite3")
DATASET_NAMES = ["Revenue", "Orders", "Customer Acquisition Cost (CAC)", "Delivery SLA", "Active Users (Zomato Dining)", "Restaurants"]

SOURCE_CATALOG = [
    {"id": "orders", "name": "Zomato Orders Lakehouse", "owner": "Marketplace Analytics", "grain": "order-cuisine-city-day", "refresh": "Hourly", "quality": "Certified", "lineage": ["Revenue", "Orders"]},
    {"id": "delivery", "name": "Zomato Delivery Events", "owner": "Logistics Intelligence", "grain": "delivery event-city-day", "refresh": "Hourly", "quality": "Certified", "lineage": ["Delivery SLA"]},
    {"id": "growth", "name": "Zomato Growth Warehouse", "owner": "Growth Marketing", "grain": "campaign-city-week", "refresh": "Weekly; latest spend delayed", "quality": "Warning", "lineage": ["Customer Acquisition Cost (CAC)"]},
    {"id": "product", "name": "Zomato Product Analytics", "owner": "Consumer Product", "grain": "platform-city-day", "refresh": "Daily", "quality": "Certified", "lineage": ["Active Users (Zomato Dining)"]},
    {"id": "restaurants", "name": "Restaurant Partner Registry", "owner": "Restaurant Success", "grain": "restaurant-segment-city-week", "refresh": "Weekly", "quality": "Certified", "lineage": ["Partner health and availability"]},
]

BUSINESS_CONTEXT = {
    "company": "Zomato Marketplace Intelligence Demo",
    "description": "A fictional Zomato-like marketplace used to demonstrate governed growth, delivery, restaurant, and customer intelligence.",
    "regions": ["Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"],
    "products": ["Food delivery", "Restaurant discovery", "Dining offers", "Gold membership"],
    "constraints": ["Restaurant partners control prep time", "Rain increases delivery time", "Campaign spend may arrive one week late", "Discounts affect contribution margin"],
    "decision_owners": ["Marketplace GM", "City Operations Lead", "Growth Marketing Lead", "Restaurant Success Lead", "Data Analyst"],
}


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    connection = get_connection()
    try:
        tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'source_%'").fetchall()
        required_tables = {f"source_{name.replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_')}" for name in DATASET_NAMES}
        existing_tables = {row[0] for row in tables}
        needs_seed = not required_tables.issubset(existing_tables)
        if tables:
            sales_table = "source_Revenue"
            try:
                oldest = connection.execute(f'SELECT MIN(Date) FROM "{sales_table}"').fetchone()[0]
                needs_seed = needs_seed or (pd.Timestamp.today() - pd.to_datetime(oldest)).days < 700
            except sqlite3.Error:
                needs_seed = True
            restaurant_columns = {row[1] for row in connection.execute('PRAGMA table_info("source_Restaurants")').fetchall()}
            if "Restaurant Name" not in restaurant_columns:
                needs_seed = True
        if needs_seed:
            for table in [row[0] for row in tables]:
                connection.execute(f'DROP TABLE IF EXISTS "{table}"')
            for name, frame in load_all_mock_data().items():
                frame.to_sql(f"source_{name.replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_')}", connection, index=False, if_exists="replace")
            connection.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, insight_id TEXT, feedback_type TEXT, note TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            connection.execute("CREATE TABLE IF NOT EXISTS actions (id INTEGER PRIMARY KEY AUTOINCREMENT, insight_id TEXT, title TEXT, status TEXT DEFAULT 'proposed', owner TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            connection.commit()
    finally:
        connection.close()


def load_dataframes() -> Dict[str, pd.DataFrame]:
    initialize_database()
    frames: Dict[str, pd.DataFrame] = {}
    connection = get_connection()
    try:
        for name in DATASET_NAMES:
            table = f"source_{name.replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_')}"
            frame = pd.read_sql_query(f'SELECT * FROM "{table}"', connection)
            frame["Date"] = pd.to_datetime(frame["Date"])
            frames[name] = frame
    finally:
        connection.close()
    return frames


def save_feedback(payload: Dict[str, Any]) -> Dict[str, Any]:
    connection = get_connection()
    try:
        cursor = connection.execute("INSERT INTO feedback (insight_id, feedback_type, note) VALUES (?, ?, ?)", (payload.get("insight_id"), payload.get("feedback_type"), payload.get("note", "")))
        connection.commit()
        return {"id": cursor.lastrowid, **payload}
    finally:
        connection.close()


def save_action(payload: Dict[str, Any]) -> Dict[str, Any]:
    connection = get_connection()
    try:
        cursor = connection.execute("INSERT INTO actions (insight_id, title, status, owner) VALUES (?, ?, ?, ?)", (payload.get("insight_id"), payload.get("title"), payload.get("status", "proposed"), payload.get("owner", "Unassigned")))
        connection.commit()
        return {"id": cursor.lastrowid, **payload}
    finally:
        connection.close()
