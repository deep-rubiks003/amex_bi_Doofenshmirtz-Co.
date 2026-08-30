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
            "confidence_reason": "Sparse history. Insufficient data to establish a baseline.",
            "current_value": round(df[value_col].sum(), 2) if 'Volume' in value_col else round(df[value_col].mean(), 2),
            "variance_pct": 0,
            "top_drivers": []
        }
        
    recent_dates = dates[-current_period_len:]
    past_dates = dates[:-current_period_len]
    
    recent_df = df[df['Date'].isin(recent_dates)]
    past_df = df[df['Date'].isin(past_dates)]
    
    if 'Volume' in kpi_def.name:
        current_val = recent_df[value_col].sum()
        past_val = past_df[value_col].sum() / len(past_dates) * len(recent_dates) 
    else:
        current_val = recent_df[value_col].mean()
        past_val = past_df[value_col].mean()

    if pd.isna(current_val):
        variance_pct = 0
    else:
        variance_pct = ((current_val - past_val) / past_val) if past_val else 0

    # Z-Score calculation for anomalies (more advanced than simple threshold)
    past_series = past_df.groupby('Date')[value_col].sum() if 'Volume' in value_col else past_df.groupby('Date')[value_col].mean()
    mean_val = past_series.mean()
    std_val = past_series.std()
    
    z_score = 0
    if std_val and not pd.isna(std_val) and std_val > 0:
        z_score = abs(current_val / len(recent_dates) - mean_val) / std_val if 'Volume' in kpi_def.name else abs(current_val - mean_val) / std_val
        
    # We combine standard materiality threshold and a Z-score > 2 for material anomalies
    is_material = (abs(variance_pct) >= kpi_def.materiality_threshold) or (z_score > 2)
    
    confidence = "High"
    confidence_reason = "Sufficient historical data and all fields present."
    
    if missing_data_flag:
        confidence = "Low"
        confidence_reason = "Missing data detected from field agents or broken sensors (e.g., Trap sensors destroyed)."
    elif kpi_def.is_new_product or len(dates) < 30:
        confidence = "Medium"
        confidence_reason = "Sparse history. Conquest scheme launched recently."
        
    # Contribution Analysis
    top_drivers = []
    if is_material and not missing_data_flag and kpi_def.name == "Inator Production Volume":
        past_by_region = past_df.groupby('Region')[value_col].sum() / len(past_dates) * len(recent_dates)
        recent_by_region = recent_df.groupby('Region')[value_col].sum()
        diff_by_region = recent_by_region - past_by_region
        
        top_region = diff_by_region.idxmin() if diff_by_region.min() < 0 else diff_by_region.idxmax()
        
        past_region_df = past_df[past_df['Region'] == top_region]
        recent_region_df = recent_df[recent_df['Region'] == top_region]
        
        past_shortages = past_region_df['Component Shortages'].sum() / len(past_dates) * len(recent_dates)
        recent_shortages = recent_region_df['Component Shortages'].sum()
        
        past_disruptions = past_region_df['Agent P Disruptions'].sum() / len(past_dates) * len(recent_dates)
        recent_disruptions = recent_region_df['Agent P Disruptions'].sum()
        
        shortage_change = (recent_shortages - past_shortages) / past_shortages if past_shortages else 0
        disruption_change = (recent_disruptions - past_disruptions) / past_disruptions if past_disruptions else 0
        
        top_drivers.append({
            "driver": "Region",
            "value": top_region,
            "impact": f"{diff_by_region[top_region]:.2f}",
            "sub_drivers": f"Shortage change: {shortage_change:.1%}, Disruption change: {disruption_change:.1%}"
        })

    return {
        "status": "success",
        "kpi_name": kpi_def.name,
        "anomaly_detected": is_material,
        "current_value": round(current_val, 2),
        "past_value": round(past_val, 2),
        "variance_pct": variance_pct,
        "z_score": round(z_score, 2),
        "confidence": confidence,
        "confidence_reason": confidence_reason,
        "top_drivers": top_drivers
    }
