"""Two years of detailed, deterministic raw Zomato-like marketplace data."""
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

CITIES = ["Bengaluru", "Delhi NCR", "Mumbai", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
CUISINES = ["North Indian", "South Indian", "Chinese", "Biryani", "Pizza", "Healthy", "Desserts"]
PLATFORMS = ["Android", "iOS", "Web"]
CHANNELS = ["Organic", "Paid Search", "Referral", "Push Notification", "Social"]
SEGMENTS = ["Enterprise Chain", "Premium Local", "High-Volume Local", "New Partner"]


def _dates():
    end = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    return end, pd.date_range(end - timedelta(days=730), end, freq="D")


def generate_orders():
    rng = np.random.default_rng(44)
    end, dates = _dates()
    rows = []
    prices = {"North Indian": 360, "South Indian": 280, "Chinese": 390, "Biryani": 430, "Pizza": 510, "Healthy": 420, "Desserts": 260}
    for date in dates:
        for city in CITIES:
            for cuisine in CUISINES:
                orders = max(10, int(rng.normal(42, 8)))
                if (end - date.to_pydatetime()).days <= 14 and city == "Bengaluru": orders = int(orders * .78)
                gross = round(orders * prices[cuisine] * rng.uniform(.9, 1.1), 2)
                discount = float(np.clip(rng.normal(.10, .03), 0, .3)) + (.025 if city == "Bengaluru" and (end - date.to_pydatetime()).days <= 14 else 0)
                net = round(gross * (1 - discount), 2)
                rows.append({"Date": date, "Order Date": date, "City": city, "Cuisine": cuisine, "Restaurant Segment": rng.choice(SEGMENTS), "Platform": rng.choice(PLATFORMS), "Marketing Channel": rng.choice(CHANNELS), "Order Status": "completed", "Gross Order Value": gross, "Discount Amount": round(gross * discount, 2), "Net Order Value": net, "Revenue": net, "Orders": orders, "Delivery Fee": round(rng.uniform(15, 45), 2), "Customer Rating": round(float(np.clip(rng.normal(4.1, .45), 1, 5)), 1)})
    return pd.DataFrame(rows)


def generate_delivery_events():
    rng = np.random.default_rng(88)
    end, dates = _dates()
    rows = []
    for date in dates:
        for city in CITIES:
            rain = int(rng.random() < (.12 if city in ["Mumbai", "Bengaluru"] else .06))
            for _ in range(12):
                prep, wait, distance = max(8, rng.normal(18, 5)), max(2, rng.normal(7, 3)), max(.5, rng.normal(4.2, 1.8))
                minutes = prep + wait + distance * 2.1 + (12 if rain else 0)
                rows.append({"Date": date, "City": city, "Rain Flag": rain, "Restaurant Prep Time": round(prep, 1), "Rider Wait Time": round(wait, 1), "Distance KM": round(distance, 2), "Delivery Minutes": round(minutes, 1), "Completed Order": 1, "Under 35 Min": int(minutes <= 35), "Delivery SLA": int(minutes <= 35)})
    return pd.DataFrame(rows)


def generate_growth_data():
    rng = np.random.default_rng(91)
    end, _ = _dates()
    rows = []
    for week in pd.date_range(end - timedelta(weeks=104), end, freq="W"):
        for city in CITIES:
            spend = max(0, rng.normal(160000, 22000)); impressions = int(spend * rng.uniform(5, 8)); clicks = int(impressions * rng.uniform(.025, .05)); customers = int(clicks * rng.uniform(.08, .16))
            if week.date() == end.date(): spend = np.nan
            rows.append({"Date": week, "Week": week, "City": city, "Campaign": rng.choice(["Monsoon Feast", "Weekend Dining", "New User Welcome", "Premium Restaurants"]), "Marketing Spend": spend, "Impressions": impressions, "Clicks": clicks, "New Customers": customers, "Conversion Rate": round(customers / clicks, 4), "Customer Acquisition Cost (CAC)": round(spend / customers, 2) if not np.isnan(spend) else np.nan})
    return pd.DataFrame(rows)


def generate_customer_activity():
    rng = np.random.default_rng(17); end, dates = _dates(); rows = []
    for date in dates:
        for city in CITIES:
            rows.append({"Date": date, "City": city, "Platform": rng.choice(PLATFORMS), "Acquisition Channel": rng.choice(CHANNELS), "Active Users (Zomato Dining)": int(rng.normal(18000, 1800)), "Repeat Users": int(rng.normal(7200, 900)), "Sessions": int(rng.normal(26000, 2400)), "Searches": int(rng.normal(14000, 1500))})
    return pd.DataFrame(rows)


def generate_restaurants():
    rng = np.random.default_rng(12); end, dates = _dates(); rows = []
    for date in dates[::7]:
        for city in CITIES:
            for segment in SEGMENTS:
                for index in range(10):
                    churned = int(rng.random() < 0.035)
                    rows.append({"Date": date, "Snapshot Date": date, "Restaurant ID": f"{city[:3].upper()}-{segment[:2].upper()}-{index:03d}", "Restaurant Name": f"{city} {segment} Kitchen {index + 1}", "City": city, "Restaurant Segment": segment, "Active Restaurants": int(not churned), "New Onboarded": int(rng.random() < .08), "Churned": churned, "Churn Reason": rng.choice(["Low order volume", "Rating decline", "Operational dispute", "Location closure"]) if churned else None, "Avg Rating": round(float(np.clip(rng.normal(4, .2), 2.5, 5)), 2), "Menu Availability Rate": round(float(np.clip(rng.normal(.94, .03), .75, 1)), 3)})
    return pd.DataFrame(rows)


def load_all_mock_data():
    orders = generate_orders()
    return {"Revenue": orders, "Orders": orders, "Customer Acquisition Cost (CAC)": generate_growth_data(), "Delivery SLA": generate_delivery_events(), "Active Users (Zomato Dining)": generate_customer_activity(), "Restaurants": generate_restaurants()}
