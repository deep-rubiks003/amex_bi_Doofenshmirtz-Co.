import os
import time
import requests
from typing import Dict, Any

def generate_narrative(insight: Dict[str, Any], persona: Any, api_key: str = None) -> Dict[str, Any]:
    """
    Generates a natural language narrative and recommendations based on the insight and persona.
    """
    start_time = time.time()
    
    prompt = f"""
    You are the Doofenshmirtz Evil Inc. BusinessIntelligence.ai KPI Storytelling Engine (a.k.a. the Report-Inator).
    
    Target Audience Persona: {persona.name} ({persona.role_description})
    
    KPI Analysis Data:
    - KPI Name: {insight.get('kpi_name')}
    - Anomaly Detected: {insight.get('anomaly_detected')}
    - Variance: {insight.get('variance_pct'):.2%}
    - Z-Score: {insight.get('z_score')}
    - Confidence: {insight.get('confidence')}
    - Confidence Reason: {insight.get('confidence_reason')}
    - Top Drivers: {insight.get('top_drivers', [])}
    
    Instructions:
    1. If the Confidence is "Low", ABSTAIN from making definitive claims. Complain about Perry the Platypus destroying your sensors or Norm forgetting to plug something in based on the "Confidence Reason".
    2. If there is an anomaly, explain WHAT happened and WHY it happened based on the Top Drivers in an evil, dramatic tone.
    3. Provide actionable recommendations tailored SPECIFICALLY to the Target Audience Persona. Dr. Doofenshmirtz needs grand evil plans, Norm just needs to fix things.
    4. Keep the tone over-the-top, slightly neurotic, and classically evil. Use markdown.
    """
    
    # Try using real GenAI if an API key is provided
    narrative = ""
    token_count = 0
    used_llm = False
    
    if api_key and api_key.strip():
        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "nvidia/nemotron-3.5-lightning:free",
                    "messages": [
                        {"role": "user", "content": prompt}
                    ]
                }
            )
            response.raise_for_status()
            data = response.json()
            narrative = data['choices'][0]['message']['content']
            token_count = data.get('usage', {}).get('total_tokens', len(prompt.split()) + len(narrative.split()))
            used_llm = True
        except Exception as e:
            narrative = f"**Curse you, API Error!** {e}\n\nFalling back to mock narrative-inator..."
    
    # Fallback / Mock Mode
    if not used_llm:
        time.sleep(1) # Simulate network latency
        token_count = 150 # Mock token count
        
        if insight.get('confidence') == 'Low':
            narrative = f"""### ⚠️ Curse You, Missing Data!

I have detected a potential issue with **{insight.get('kpi_name')}**, but I cannot make a definitive conclusion. Why? Because of **Low Confidence**!

**Reason**: {insight.get('confidence_reason')}

**Recommended Next Steps:**
- **Norm**: Go fix the sensors! I don't pay you... well I don't pay you at all, but still, go fix them!
- **{persona.name}**: Please wait for the data refresh before we launch the next phase of our Tri-State Area takeover."""
        elif insight.get('kpi_name') == 'Inator Production Volume' and insight.get('anomaly_detected'):
            if "Tri-State Area - East" in persona.allowed_regions:
                if "Doofenshmirtz" in persona.name:
                    narrative = f"""### Production is down {insight.get('variance_pct'):.1%}?! Unacceptable!

Overall Inator production has plummeted in the current period. Z-Score is at {insight.get('z_score')} - that's off the charts!

**Root Cause Analysis:**
The primary driver is the **Tri-State Area - East** factory. It seems we have massive component shortages (who forgot to order the Self-Destruct Buttons again?!) AND a massive spike in Agent P disruptions! 

**Evil Strategic Recommendations (CEO):**
- **Action**: Relocate the East factory immediately! Or better yet, build a Decoy-Factory-Inator!
- **Action**: Fast-track the new platypus-proof reinforced doors.
- **Owner**: Me, Dr. Heinz Doofenshmirtz! (And maybe Norm)."""
                else:
                    narrative = f"""### East Region Production Alert (Beep Boop)

Your region's production has dropped, causing a global {insight.get('variance_pct'):.1%} variance.

**What Happened:**
Agent P disruptions increased drastically and component shortages are rampant in the East.

**Tactical Recommendations (Norm):**
- **Action**: Order more Self-Destruct buttons.
- **Action**: Clean up the trap debris in Sector 4.
- **Owner**: You (Norm). Be a good robot."""
            else:
                 narrative = f"""### Production Down {insight.get('variance_pct'):.1%}
                 
Overall production has dropped. The primary driver is outside your authorized regions (East). Your region is performing nominally. No immediate action required on your part."""
                 
        elif insight.get('confidence') == 'Medium' and 'Sparse history' in insight.get('confidence_reason'):
            narrative = f"""### 📈 Early Trend: {insight.get('kpi_name')}

**Note**: This scheme was just launched. Confidence is **Medium** due to sparse history (14 days).

**Observation:**
We are seeing a steady growth in mind-controlled citizens! Mwahaha! Average controlled is around {insight.get('current_value')}.

**Recommendation:**
- Turn up the transmitter power to 11. 
- Wait another 16 days to establish a formal baseline of evil."""
        else:
            narrative = f"""### Metric Stable: {insight.get('kpi_name')}
            
No material anomaly detected. Everything is proceeding according to my evil design."""

    latency = time.time() - start_time
    
    return {
        "narrative": narrative,
        "telemetry": {
            "used_llm": used_llm,
            "latency_seconds": round(latency, 2),
            "estimated_tokens": token_count
        }
    }
