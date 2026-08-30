import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_generator import load_all_mock_data
from semantic_layer import KPI_DICTIONARY, PERSONAS
from engine import analyze_kpi
from llm_service import generate_narrative
import time

st.set_page_config(page_title="Doofenshmirtz Evil Inc. BI", layout="wide")

# --- CSS Styling for Evil Lair Feel ---
st.markdown("""
<style>
    .reportview-container {
        background: #000000;
    }
    .metric-card {
        background-color: #111111;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,255,0,0.1);
        margin-bottom: 20px;
        border-left: 4px solid #00FF00;
        color: #FFFFFF;
    }
    .metric-card-anomaly {
        border-left: 4px solid #FF00FF;
    }
    .llm-insight {
        background-color: #1a1a1a;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #333333;
        margin-top: 20px;
        color: #00FF00;
        font-family: monospace;
    }
    .telemetry-box {
        font-family: monospace;
        background-color: #050505;
        padding: 10px;
        border-radius: 5px;
        color: #888888;
        font-size: 0.85em;
        border: 1px dashed #444444;
    }
    h1, h2, h3 {
        color: #00FF00 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar ---
st.sidebar.title("⚙️ Evil Settings")
selected_persona_name = st.sidebar.selectbox("Select Persona", list(PERSONAS.keys()))
persona = PERSONAS[selected_persona_name]
api_key = st.sidebar.text_input("OpenRouter API Key (Optional)", type="password", help="If left blank, the app will run in Mock Mode.")

st.sidebar.markdown(f"**Current Role:**\n{persona.role_description}")
st.sidebar.markdown(f"**Data Entitlements:**\n{', '.join(persona.allowed_regions)}")

# --- Load Data ---
@st.cache_data
def get_mock_data():
    return load_all_mock_data()

all_data = get_mock_data()

# --- Main App ---
st.title("🔋 The Report-Inator 3000")
st.markdown("Translating raw evil metrics into actionable, persona-driven narratives for Tri-State Area domination.")

st.divider()

allowed_kpis = persona.allowed_kpis

tabs = st.tabs(allowed_kpis)

for i, kpi_name in enumerate(allowed_kpis):
    with tabs[i]:
        kpi_def = KPI_DICTIONARY[kpi_name]
        df = all_data[kpi_name].copy()
        
        # Row-Level Security
        if "Region" in df.columns:
            df = df[df['Region'].isin(persona.allowed_regions)]
            
        st.subheader(kpi_name)
        st.caption(f"Source: {kpi_def.source_system} | Grain: {kpi_def.grain}")
        
        # Engine execution
        engine_start_time = time.time()
        insight = analyze_kpi(df, kpi_def)
        engine_latency = time.time() - engine_start_time
        
        if insight['status'] == 'error':
            st.error(insight['message'])
            continue
            
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Current Period", f"{insight['current_value']:,.2f}")
        
        variance_color = "normal" if kpi_name == "Inator Production Volume" else "inverse" # Up is good for production, up is bad for platypus intervention
        col2.metric("Variance", f"{insight['variance_pct']:.1%}", delta_color=variance_color)
        
        col3.metric("Z-Score", insight.get('z_score', 0))
        
        confidence_color = "#00FF00" if insight['confidence'] == 'High' else "orange" if insight['confidence'] == 'Medium' else "red"
        col4.markdown(f"**Confidence:** <span style='color:{confidence_color}'>{insight['confidence']}</span>", unsafe_allow_html=True)
        
        # Charts
        if not df.empty and kpi_name in df.columns:
            if kpi_name == "Inator Production Volume":
                # Multi-axis chart: Production vs Disruptions
                chart_df = df.groupby('Date').sum().reset_index()
                fig = go.Figure()
                fig.add_trace(go.Bar(x=chart_df['Date'], y=chart_df[kpi_name], name='Production Volume', marker_color='#00FF00'))
                fig.add_trace(go.Scatter(x=chart_df['Date'], y=chart_df['Agent P Disruptions'], name='Agent P Disruptions', yaxis='y2', mode='lines', line=dict(color='red', width=3)))
                fig.update_layout(
                    title="Production vs Disruptions",
                    yaxis=dict(title='Production Volume'),
                    yaxis2=dict(title='Agent P Disruptions', overlaying='y', side='right'),
                    template='plotly_dark'
                )
                st.plotly_chart(fig, use_container_width=True)
            elif kpi_name == "Platypus Intervention Rate":
                # Line chart
                chart_df = df.groupby('Date')[kpi_name].mean().reset_index()
                fig = px.line(chart_df, x="Date", y=kpi_name, title=f"{kpi_name} Trend", template='plotly_dark')
                fig.update_traces(line_color='#FF00FF')
                st.plotly_chart(fig, use_container_width=True)
            else:
                chart_df = df.groupby('Date')[kpi_name].mean().reset_index()
                fig = px.area(chart_df, x="Date", y=kpi_name, title=f"{kpi_name} Trend", template='plotly_dark')
                fig.update_traces(line_color='#00FF00', fillcolor='rgba(0, 255, 0, 0.2)')
                st.plotly_chart(fig, use_container_width=True)
            
        # Action Area
        if st.button(f"Generate Evil Plot & Next Steps", key=f"btn_{kpi_name}"):
            with st.spinner("Synthesizing evil narrative..."):
                llm_response = generate_narrative(insight, persona, api_key)
                
                st.markdown("<div class='llm-insight'>", unsafe_allow_html=True)
                st.markdown(llm_response['narrative'])
                
                if insight.get('top_drivers'):
                    st.markdown("#### 🔬 Deterministic Evidence (Non-LLM)")
                    for driver in insight['top_drivers']:
                        st.markdown(f"- **{driver['driver']} ({driver['value']})**: Impacted variance by {driver['impact']}. ({driver['sub_drivers']})")
                
                st.markdown("</div>", unsafe_allow_html=True)
                
                with st.expander("🛠️ Runtime Telemetry & Explainability"):
                    st.markdown("<div class='telemetry-box'>", unsafe_allow_html=True)
                    st.write(f"- Mode: {'GenAI API' if llm_response['telemetry']['used_llm'] else 'Mock Fallback-Inator'}")
                    st.write(f"- Deterministic Engine Latency: {engine_latency:.4f}s")
                    st.write(f"- LLM Synthesis Latency: {llm_response['telemetry']['latency_seconds']}s")
                    st.write(f"- Estimated LLM Tokens: {llm_response['telemetry']['estimated_tokens']}")
                    st.write(f"- LLM Input Context: Confidence={insight['confidence']}, Z-Score={insight.get('z_score', 0)}, Anomaly={insight['anomaly_detected']}, Persona={persona.name}")
                    st.markdown("</div>", unsafe_allow_html=True)
