"""
Data Generator
Simulates realistic data to demonstrate multi-factor movements, missing data, and sparse history.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_inator_production_data() -> pd.DataFrame:
    """
    Scenario 1: Multivariate KPI movement.
    Generates 90 days of daily production data.
    In the last 7 days, overall volume drops due to Platypus disruptions in the East Region,
    and a specific shortage of 'Self-Destruct Buttons'.
    """
    np.random.seed(42)
    end_date = datetime.today()
    start_date = end_date - timedelta(days=90)
    dates = pd.date_range(start_date, end_date)
    
    regions = ["Tri-State Area - North", "Tri-State Area - South", "Tri-State Area - East", "Tri-State Area - West"]
    
    data = []
    for date in dates:
        is_anomaly = (end_date - date).days <= 7
        
        for region in regions:
            base_capacity = np.random.normal(500, 50)
            component_shortages = np.random.normal(20, 5)
            agent_p_disruptions = np.random.normal(5, 2)
            
            if is_anomaly:
                if region == "Tri-State Area - East":
                    # Major disruption and button shortage in the East
                    agent_p_disruptions += np.random.normal(150, 20)
                    component_shortages += np.random.normal(80, 10)
                else:
                    # Minor ripple effect
                    component_shortages += 10
            
            # Ensure non-negative
            base_capacity = max(0, int(base_capacity))
            component_shortages = max(0, int(component_shortages))
            agent_p_disruptions = max(0, int(agent_p_disruptions))
            
            # Inator Production Volume formula
            production_volume = max(0, base_capacity - component_shortages - agent_p_disruptions)
            
            data.append({
                "Date": date,
                "Region": region,
                "Base Capacity": base_capacity,
                "Component Shortages": component_shortages,
                "Agent P Disruptions": agent_p_disruptions,
                "Inator Production Volume": production_volume
            })
            
    return pd.DataFrame(data)

def generate_platypus_intervention_data() -> pd.DataFrame:
    """
    Scenario 2: Low-confidence / Missing Data scenario.
    Generates 12 weeks of weekly intervention data.
    The most recent week shows a huge spike in intervention rate, but 'Traps Set' data is missing (NaN)
    because the trap sensors were destroyed.
    """
    end_date = datetime.today()
    start_date = end_date - timedelta(weeks=12)
    dates = pd.date_range(start_date, end_date, freq='W')
    
    regions = ["Tri-State Area - North", "Tri-State Area - South", "Tri-State Area - East", "Tri-State Area - West"]
    trap_types = ["Net", "Laser", "Trapdoor", "Self-Destruct"]
    
    data = []
    for date in dates:
        is_last_week = date == dates[-1]
        
        for region in regions:
            for trap in trap_types:
                traps_set = np.random.normal(50, 10)
                successful_infiltrations = np.random.normal(10, 3)
                
                if is_last_week and region == "Tri-State Area - East" and trap == "Self-Destruct":
                    # Trap sensors destroyed, data missing, but we know infiltrations happened
                    successful_infiltrations = 45
                    traps_set = np.nan
                elif is_last_week:
                    traps_set = np.random.normal(50, 10)
                    
                if not np.isnan(traps_set):
                    traps_set = max(1, int(traps_set))
                successful_infiltrations = max(0, int(successful_infiltrations))
                
                intervention_rate = round(successful_infiltrations / traps_set, 2) if not np.isnan(traps_set) else np.nan
                
                data.append({
                    "Date": date,
                    "Region": region,
                    "Trap Type": trap,
                    "Traps Set": traps_set,
                    "Successful Infiltrations": successful_infiltrations,
                    "Platypus Intervention Rate": intervention_rate
                })
            
    return pd.DataFrame(data)

def generate_conquest_data() -> pd.DataFrame:
    """
    Scenario 3: Sparse history.
    Generates only 14 days of daily data for the newly launched Tri-State Mind Control Scheme.
    """
    end_date = datetime.today()
    start_date = end_date - timedelta(days=14)
    dates = pd.date_range(start_date, end_date)
    
    regions = ["Tri-State Area - North", "Tri-State Area - South", "Tri-State Area - East", "Tri-State Area - West"]
    
    data = []
    for date in dates:
        for region in regions:
            days_since_launch = (date - start_date).days
            total_population = 500000
            
            # Growth curve
            citizens_controlled = int(np.random.normal(1000 + (days_since_launch * 5000), 2000))
            citizens_controlled = max(0, citizens_controlled)
            
            progress = citizens_controlled / total_population
            
            data.append({
                "Date": date,
                "Region": region,
                "Citizens Controlled": citizens_controlled,
                "Total Population": total_population,
                "Tri-State Area Conquest Progress": progress
            })
            
    return pd.DataFrame(data)

def load_all_mock_data():
    return {
        "Inator Production Volume": generate_inator_production_data(),
        "Platypus Intervention Rate": generate_platypus_intervention_data(),
        "Tri-State Area Conquest Progress": generate_conquest_data()
    }
