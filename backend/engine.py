import pandas as pd
import numpy as np
from typing import Dict, Any
from semantic_layer import KPIDefinition

def analyze_kpi(df: pd.DataFrame, kpi_def: KPIDefinition) -> Dict[str, Any]:
    """
    Analyzes a KPI dataframe to detect anomalies and identify root causes using Z-Scores.
    """
    if df.empty:
        return {"status": "error", "message": "No data available."}
        
    df = df.copy()
    if kpi_def.name == "Active Users (Feature X)" and "Feature" in df.columns:
        df = df[df["Feature"] == "Feature X"].copy()
    value_col = kpi_def.name
    missing_data_flag = df.isnull().values.any()
    
    if kpi_def.grain == "daily":
        current_period_len = 7
    elif kpi_def.grain == "weekly":
        current_period_len = 1
    else:
        current_period_len = 1
        
    dates = sorted(df['Date'].unique())
    if len(dates) <= current_period_len:
        # Sparse history
        return {
            "status": "success",
            "kpi_name": kpi_def.name,
            "anomaly_detected": False,
            "confidence": "Low",
            "confidence_reason": "Sparse history. Insufficient data to establish a formal statistical baseline.",
            "current_value": round(df[value_col].sum(), 2) if kpi_def.name in ('Revenue', 'Orders') else round(df[value_col].mean(), 2),
            "variance_pct": 0,
            "top_drivers": []
        }
        
    recent_dates = dates[-current_period_len:]
    past_dates = dates[:-current_period_len]
    
    recent_df = df[df['Date'].isin(recent_dates)]
    past_df = df[df['Date'].isin(past_dates)]
    
    additive = kpi_def.name in ('Revenue', 'Orders')
    if additive:
        current_val = recent_df[value_col].sum()
        past_val = past_df[value_col].sum() / len(past_dates) * len(recent_dates) 
    else:
        current_val = recent_df[value_col].mean()
        past_val = past_df[value_col].mean()

    if pd.isna(current_val):
        variance_pct = 0
    else:
        variance_pct = ((current_val - past_val) / past_val) if past_val else 0

    # Z-Score calculation for anomalies
    past_series = past_df.groupby('Date')[value_col].sum() if additive else past_df.groupby('Date')[value_col].mean()
    mean_val = past_series.mean()
    std_val = past_series.std()
    
    z_score = 0
    if std_val and not pd.isna(std_val) and std_val > 0:
        z_score = abs(current_val / len(recent_dates) - mean_val) / std_val if additive else abs(current_val - mean_val) / std_val
        
    # We combine standard materiality threshold and a Z-score > 2 for material anomalies
    is_material = (abs(variance_pct) >= kpi_def.materiality_threshold) or (z_score > 2)
    
    confidence = "High"
    confidence_reason = "Sufficient historical data and all fields present across all dimensions."
    
    if missing_data_flag:
        confidence = "Low"
        confidence_reason = f"Missing data detected in underlying source system: {kpi_def.source_system}. Likely ETL delay."
    elif kpi_def.is_new_product or len(dates) < 30:
        confidence = "Medium"
        confidence_reason = "Sparse history. Metric tracked for less than 30 days."
        
    # Contribution Analysis
    top_drivers = []
    if is_material and not missing_data_flag and kpi_def.name == "Revenue":
        dimension = 'City' if 'City' in df.columns else 'Region'
        past_by_region = past_df.groupby(dimension)[value_col].sum() / len(past_dates) * len(recent_dates)
        recent_by_region = recent_df.groupby(dimension)[value_col].sum()
        diff_by_region = recent_by_region.subtract(past_by_region, fill_value=0)
        
        top_region = diff_by_region.idxmin() if diff_by_region.min() < 0 else diff_by_region.idxmax()
        
        past_region_df = past_df[past_df[dimension] == top_region]
        recent_region_df = recent_df[recent_df[dimension] == top_region]
        
        volume_col = 'Orders' if 'Orders' in df.columns else 'Units Sold'
        past_vol = past_region_df[volume_col].sum() / len(past_dates) * len(recent_dates)
        recent_vol = recent_region_df[volume_col].sum()
        
        price_col = 'Net Order Value' if 'Net Order Value' in df.columns else 'Average Price'
        past_price = past_region_df[price_col].sum() / past_vol if past_vol else 0
        recent_price = recent_region_df[price_col].sum() / recent_vol if recent_vol else 0
        
        vol_change = (recent_vol - past_vol) / past_vol if past_vol else 0
        price_change = (recent_price - past_price) / past_price if past_price else 0
        
        top_drivers.append({
            "driver": "Region",
            "value": top_region,
            "impact": f"${diff_by_region[top_region]:,.2f}",
            "sub_drivers": f"Volume change: {vol_change:.1%}, Price change: {price_change:.1%}"
        })

    # Generic deterministic contribution analysis for marketplace dimensions.
    if is_material and not missing_data_flag and not top_drivers and "City" in df.columns:
        city_recent = recent_df.groupby("City")[value_col].sum() if additive else recent_df.groupby("City")[value_col].mean()
        city_past = past_df.groupby("City")[value_col].sum() / len(past_dates) * len(recent_dates) if additive else past_df.groupby("City")[value_col].mean()
        city_diff = city_recent.subtract(city_past, fill_value=0).sort_values()
        for city, impact in city_diff.abs().sort_values(ascending=False).head(3).items():
            signed_impact = city_diff[city]
            top_drivers.append({
                "driver": "City",
                "value": city,
                "impact": round(float(signed_impact), 2),
                "sub_drivers": f"Contribution to movement: {float(signed_impact):+.2f}"
            })

    return {
        "status": "success",
        "kpi_name": kpi_def.name,
        "anomaly_detected": is_material,
        "current_value": round(current_val, 2) if not pd.isna(current_val) else None,
        "past_value": round(past_val, 2) if not pd.isna(past_val) else None,
        "variance_pct": round(variance_pct, 4) if not pd.isna(variance_pct) else 0,
        "z_score": round(z_score, 2),
        "confidence": confidence,
        "confidence_reason": confidence_reason,
        "top_drivers": top_drivers
    }
