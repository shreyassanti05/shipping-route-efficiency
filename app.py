"""
Nassau Candy - Factory-to-Customer Shipping Route Efficiency Dashboard
Main Streamlit Application Entry Point
"""
import streamlit as st
import pandas as pd
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.preprocessing import load_data, clean_data, add_state_abbreviations
from utils.feature_engineering import engineer_all_features
from utils.kpi_calculations import (
    route_kpis, state_kpis, ship_mode_kpis, factory_kpis, overall_kpis
)

st.set_page_config(
    page_title="Nassau Candy | Shipping Route Efficiency",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1A1F2E 0%, #252B3B 100%);
    border: 1px solid rgba(255,107,53,0.2);
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}
[data-testid="stMetric"] label { color: #9CA3AF !important; font-size: 0.85rem !important; }
[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #FAFAFA !important; font-weight: 600 !important; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    background: rgba(255,107,53,0.1); border-radius: 8px;
    border: 1px solid rgba(255,107,53,0.2); padding: 8px 16px;
}
.stTabs [aria-selected="true"] { background: rgba(255,107,53,0.3) !important; }
div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0E1117 0%, #1A1F2E 100%);
    border-right: 1px solid rgba(255,107,53,0.15);
}
h1, h2, h3 { letter-spacing: -0.02em; }
.block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_and_process_data():
    """Load, clean, and engineer features. Cached for performance."""
    df = load_data()
    df = clean_data(df)
    df = add_state_abbreviations(df)
    df = engineer_all_features(df)
    return df


# ── Load Data ──
df = load_and_process_data()

# ── Sidebar Filters ──
st.sidebar.image("https://img.icons8.com/color/96/candy.png", width=60)
st.sidebar.title("🍬 Nassau Candy")
st.sidebar.caption("Shipping Route Efficiency Dashboard")
st.sidebar.divider()

st.sidebar.subheader("🔍 Filters")

# Date range
min_date = df['Order Date'].min().date()
max_date = df['Order Date'].max().date()
date_range = st.sidebar.date_input("📅 Date Range", value=(min_date, max_date),
                                    min_value=min_date, max_value=max_date)

# Region filter
all_regions = sorted(df['Region'].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("🌎 Regions", all_regions, default=all_regions)

# State filter
available_states = sorted(df[df['Region'].isin(selected_regions)]['State/Province'].dropna().unique().tolist())
selected_states = st.sidebar.multiselect("📍 States", available_states, default=available_states)

# Ship mode filter
all_modes = sorted(df['Ship Mode'].dropna().unique().tolist())
selected_modes = st.sidebar.multiselect("🚚 Ship Modes", all_modes, default=all_modes)

# Lead time threshold
lt_threshold = st.sidebar.slider("⏱️ Lead Time Threshold (days)", 1, 30, 5)

# Apply filters
filtered = df.copy()
if len(date_range) == 2:
    filtered = filtered[
        (filtered['Order Date'].dt.date >= date_range[0]) &
        (filtered['Order Date'].dt.date <= date_range[1])
    ]
filtered = filtered[filtered['Region'].isin(selected_regions)]
filtered = filtered[filtered['State/Province'].isin(selected_states)]
filtered = filtered[filtered['Ship Mode'].isin(selected_modes)]

# Recalculate delay based on user threshold
filtered['Delayed'] = filtered['Lead Time'] > lt_threshold

# Store in session state
st.session_state['filtered_df'] = filtered
st.session_state['lt_threshold'] = lt_threshold

# Sidebar stats
st.sidebar.divider()
st.sidebar.metric("Filtered Records", f"{len(filtered):,}")
st.sidebar.metric("Unique Routes", filtered['Route'].nunique())

# ── Navigation ──
overview = st.Page("pages/1_Overview.py", title="Overview", icon="📊", default=True)
route_eff = st.Page("pages/2_Route_Efficiency.py", title="Route Efficiency", icon="🛤️")
geo = st.Page("pages/3_Geographic_Analysis.py", title="Geographic Analysis", icon="🗺️")
ship_mode = st.Page("pages/4_Ship_Mode_Analysis.py", title="Ship Mode Analysis", icon="🚚")
drilldown = st.Page("pages/5_Route_Drilldown.py", title="Route Drill-Down", icon="🔍")

pg = st.navigation([overview, route_eff, geo, ship_mode, drilldown])
pg.run()
