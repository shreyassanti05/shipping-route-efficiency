"""
Page 2: Route Efficiency Analysis
Detailed route-level performance benchmarking.
"""
import streamlit as st
import pandas as pd
from utils.kpi_calculations import route_kpis, best_routes, worst_routes
from utils.visualizations import (
    bar_top_routes, bar_worst_routes, delay_frequency_chart,
    efficiency_score_scatter,
)

df = st.session_state.get('filtered_df', pd.DataFrame())
if df.empty:
    st.warning("No data available. Please adjust filters.")
    st.stop()

st.title("🛤️ Route Efficiency Analysis")
st.caption("Benchmark factory-to-customer shipping routes by performance")

# Calculate route KPIs
r_kpis = route_kpis(df)

# ── Summary Cards ──
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Routes", len(r_kpis))
col2.metric("Best Avg LT", f"{r_kpis['avg_lead_time'].min():.1f} days")
col3.metric("Worst Avg LT", f"{r_kpis['avg_lead_time'].max():.1f} days")
col4.metric("Avg Efficiency", f"{r_kpis['efficiency_score'].mean():.0f}/100")

st.divider()

# ── Route Count Selector ──
n_routes = st.slider("Number of routes to display", 5, 25, 10)

# ── Top & Worst Routes ──
tab1, tab2, tab3 = st.tabs(["🏆 Best Routes", "⚠️ Worst Routes", "🔴 Highest Delay Rates"])
with tab1:
    st.plotly_chart(bar_top_routes(r_kpis, n_routes), use_container_width=True)
    st.dataframe(best_routes(r_kpis, n_routes), use_container_width=True, hide_index=True)
with tab2:
    st.plotly_chart(bar_worst_routes(r_kpis, n_routes), use_container_width=True)
    st.dataframe(worst_routes(r_kpis, n_routes), use_container_width=True, hide_index=True)
with tab3:
    st.plotly_chart(delay_frequency_chart(r_kpis, n_routes), use_container_width=True)

st.divider()

# ── Efficiency Score Scatter ──
st.plotly_chart(efficiency_score_scatter(r_kpis), use_container_width=True)

# ── Full Route Table ──
st.subheader("📋 Complete Route Analysis")
st.dataframe(
    r_kpis.sort_values('efficiency_score', ascending=False),
    use_container_width=True, hide_index=True, height=500,
    column_config={
        "avg_lead_time": st.column_config.NumberColumn("Avg Lead Time", format="%.1f days"),
        "std_lead_time": st.column_config.NumberColumn("Std Dev", format="%.1f"),
        "delay_pct": st.column_config.ProgressColumn("Delay %", min_value=0, max_value=100, format="%.1f%%"),
        "efficiency_score": st.column_config.ProgressColumn("Efficiency", min_value=0, max_value=100, format="%.0f"),
        "total_sales": st.column_config.NumberColumn("Sales", format="$%.0f"),
        "total_profit": st.column_config.NumberColumn("Profit", format="$%.0f"),
        "avg_risk_score": st.column_config.NumberColumn("Risk Score", format="%.1f"),
    },
)
