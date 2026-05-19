"""
Page 3: Geographic Analysis
US heatmaps, factory locations, bottleneck detection.
"""
import streamlit as st
import pandas as pd
from utils.kpi_calculations import state_kpis
from utils.maps import (
    us_heatmap, delay_heatmap, factory_locations_map,
    factory_to_state_routes_map, bottleneck_map, shipment_volume_map,
)

df = st.session_state.get('filtered_df', pd.DataFrame())
if df.empty:
    st.warning("No data available. Please adjust filters.")
    st.stop()

st.title("🗺️ Geographic Shipping Analysis")
st.caption("Visualize logistics performance across the United States")

# State KPIs
s_kpis = state_kpis(df)

# ── Map Type Selector ──
tab1, tab2, tab3, tab4 = st.tabs([
    "⏱️ Lead Time Map", "🔴 Delay Map", "📦 Volume Map", "🚨 Bottlenecks"
])

with tab1:
    st.plotly_chart(us_heatmap(s_kpis), use_container_width=True)
with tab2:
    st.plotly_chart(delay_heatmap(s_kpis), use_container_width=True)
with tab3:
    st.plotly_chart(shipment_volume_map(s_kpis), use_container_width=True)
with tab4:
    threshold = st.slider("Bottleneck Delay Threshold (%)", 10, 90, 50)
    st.plotly_chart(bottleneck_map(s_kpis, threshold), use_container_width=True)
    bottleneck_states = s_kpis[s_kpis['delay_pct'] >= threshold]
    if len(bottleneck_states) > 0:
        st.error(f"🚨 {len(bottleneck_states)} bottleneck state(s) detected!")
        st.dataframe(bottleneck_states.sort_values('delay_pct', ascending=False),
                     use_container_width=True, hide_index=True)
    else:
        st.success("✅ No bottleneck states at this threshold.")

st.divider()

# ── Factory Locations & Route Map ──
st.subheader("🏭 Factory Locations & Shipping Routes")
col1, col2 = st.columns([1, 1])
with col1:
    st.plotly_chart(factory_locations_map(), use_container_width=True)
with col2:
    n_routes = st.slider("Top routes to display", 10, 50, 20)
    st.plotly_chart(factory_to_state_routes_map(df, n_routes), use_container_width=True)

st.divider()

# ── State-Level Analysis Table ──
st.subheader("📋 State-Level Performance")
st.dataframe(
    s_kpis.sort_values('avg_lead_time', ascending=False),
    use_container_width=True, hide_index=True,
    column_config={
        "avg_lead_time": st.column_config.NumberColumn("Avg Lead Time", format="%.1f days"),
        "delay_pct": st.column_config.ProgressColumn("Delay %", min_value=0, max_value=100, format="%.1f%%"),
        "shipment_count": st.column_config.NumberColumn("Shipments", format="%d"),
        "total_sales": st.column_config.NumberColumn("Sales", format="$%.0f"),
        "total_profit": st.column_config.NumberColumn("Profit", format="$%.0f"),
    },
)
