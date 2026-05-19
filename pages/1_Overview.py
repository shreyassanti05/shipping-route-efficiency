"""
Page 1: Overview Dashboard
High-level KPIs, trends, and summary visualizations.
"""
import streamlit as st
import pandas as pd
from utils.kpi_calculations import overall_kpis, route_kpis, best_routes, worst_routes, factory_kpis
from utils.visualizations import (
    monthly_trend, lead_time_distribution, delay_by_region,
    factory_performance_radar, bar_top_routes, bar_worst_routes,
)

df = st.session_state.get('filtered_df', pd.DataFrame())
if df.empty:
    st.warning("No data available. Please adjust filters.")
    st.stop()

# ── Header ──
st.title("📊 Shipping Route Efficiency Overview")
st.caption("Real-time logistics performance intelligence for Nassau Candy Distributor")

# ── KPI Cards ──
kpis = overall_kpis(df)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("📦 Total Shipments", f"{kpis['total_shipments']:,}")
c2.metric("⏱️ Avg Lead Time", f"{kpis['avg_lead_time']} days")
c3.metric("🔴 Delay Rate", f"{kpis['delay_pct']}%")
c4.metric("💰 Total Sales", f"${kpis['total_sales']:,.0f}")
c5.metric("📈 Gross Profit", f"${kpis['total_profit']:,.0f}")

st.divider()

c6, c7, c8, c9 = st.columns(4)
c6.metric("🗺️ States Covered", kpis['unique_states'])
c7.metric("🛤️ Unique Routes", kpis['unique_routes'])
c8.metric("🏭 Factories", kpis['unique_factories'])
c9.metric("⏱️ Median Lead Time", f"{kpis['median_lead_time']} days")

st.divider()

# ── Monthly Trend ──
st.plotly_chart(monthly_trend(df), use_container_width=True)

# ── Top & Worst Routes Side-by-Side ──
r_kpis = route_kpis(df)
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(bar_top_routes(r_kpis, 5), use_container_width=True)
with col2:
    st.plotly_chart(bar_worst_routes(r_kpis, 5), use_container_width=True)

# ── Lead Time Distribution & Region Delays ──
col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(lead_time_distribution(df), use_container_width=True)
with col4:
    st.plotly_chart(delay_by_region(df), use_container_width=True)

# ── Factory Performance ──
f_kpis = factory_kpis(df)
st.plotly_chart(factory_performance_radar(f_kpis), use_container_width=True)

# ── Raw Data Preview ──
with st.expander("📋 View Raw Data Sample"):
    st.dataframe(df.head(100), use_container_width=True, height=400)
