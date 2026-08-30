"""
Semantic Layer & Configuration
Defines KPIs, data lineage, materiality thresholds, and role-based access controls.
"""
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class KPIDefinition:
    name: str
    grain: str # daily, weekly, monthly
    source_system: str
    formula: str
    drivers: List[str]
    materiality_threshold: float # Percentage change considered material (e.g., 0.05 for 5%)
    is_new_product: bool = False

# Dictionary defining the semantics of our business metrics
KPI_DICTIONARY: Dict[str, KPIDefinition] = {
    "Inator Production Volume": KPIDefinition(
        name="Inator Production Volume",
        grain="daily",
        source_system="Evil Corp ERP",
        formula="Base Capacity - Component Shortages - Agent P Disruptions",
        drivers=["Base Capacity", "Component Shortages", "Agent P Disruptions", "Region"],
        materiality_threshold=0.08
    ),
    "Platypus Intervention Rate": KPIDefinition(
        name="Platypus Intervention Rate",
        grain="weekly",
        source_system="Trap Sensor DB & OWCA Alerts",
        formula="Successful Infiltrations / Traps Set",
        drivers=["Traps Set", "Successful Infiltrations", "Trap Type"],
        materiality_threshold=0.15
    ),
    "Tri-State Area Conquest Progress": KPIDefinition(
        name="Tri-State Area Conquest Progress",
        grain="daily",
        source_system="Mind Control Broadcast DB",
        formula="Citizens Controlled / Total Population",
        drivers=["Broadcast Range", "Antenna Power"],
        materiality_threshold=0.10,
        is_new_product=True # Represents a recently launched conquest scheme
    )
}

# Role-Based Access Control (Entitlements)
@dataclass
class Persona:
    name: str
    role_description: str
    allowed_regions: List[str]
    allowed_kpis: List[str]

PERSONAS = {
    "Dr. Heinz Doofenshmirtz (CEO)": Persona(
        name="Dr. Heinz Doofenshmirtz (CEO)",
        role_description="Evil genius and founder. Needs strategic, high-level overview of overall conquest progress and Platypus threats.",
        allowed_regions=["Tri-State Area - North", "Tri-State Area - South", "Tri-State Area - East", "Tri-State Area - West"],
        allowed_kpis=["Inator Production Volume", "Platypus Intervention Rate", "Tri-State Area Conquest Progress"]
    ),
    "Norm the Robot (Operations)": Persona(
        name="Norm the Robot (Operations)",
        role_description="Operations and maintenance robot. Needs tactical data on supply chain bottlenecks and localized production metrics.",
        allowed_regions=["Tri-State Area - North", "Tri-State Area - East"], # Norm only has jurisdiction over the factory locations
        allowed_kpis=["Inator Production Volume", "Platypus Intervention Rate"]
    )
}
