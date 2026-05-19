"""
Page 4: Ship Mode Analysis
Compare shipping method performance.
"""
import streamlit as st
import pandas as pd
from utils.kpi_calculations import ship_mode_kpis
from utils.visualizations import (
    ship_mode_comparison, ship_mode_cost_vs_speed,
    lead_time_distribution, lead_time_violin,
)

df = st.session_state.get('filtered_df', pd.DataFrame())
if df.empty:
    st.warning("No data available. Please adjust filters.")
    st.stop()

st.title("🚚 Ship Mode Performance Analysis")
st.caption("Evaluate and compare shipping method efficiency")

sm_kpis = ship_mode_kpis(df)

# ── KPI Cards per Ship Mode ──
cols = st.columns(len(sm_kpis))
for i, (_, row) in enumerate(sm_kpis.iterrows()):
    with cols[i]:
        st.markdown(f"### {row['Ship Mode']}")
        st.metric("Avg Lead Time", f"{row['avg_lead_time']:.1f} days")
        st.metric("Delay Rate", f"{row['delay_pct']:.1f}%")
        st.metric("Shipments", f"{row['shipment_count']:,}")
        st.metric("Profit Margin", f"{row['profit_margin']:.1f}%")

st.divider()

# ── Comparison Charts ──
tab1, tab2, tab3 = st.tabs(["📊 Performance", "💰 Cost vs Speed", "📦 Distributions"])

with tab1:
    st.plotly_chart(ship_mode_comparison(sm_kpis), use_container_width=True)

    # Ship mode by region
    st.subheader("Ship Mode Performance by Region")
    sm_region = df.groupby(['Ship Mode', 'Region']).agg(
        avg_lt=('Lead Time', 'mean'), delay_pct=('Delayed', 'mean'),
        count=('Order ID', 'count'),
    ).reset_index()
    sm_region['delay_pct'] = (sm_region['delay_pct'] * 100).round(1)

    import plotly.express as px
    fig = px.bar(sm_region, x='Region', y='avg_lt', color='Ship Mode',
                 barmode='group', title='⏱️ Avg Lead Time by Region & Ship Mode',
                 labels={'avg_lt': 'Avg Lead Time (days)'},
                 color_discrete_sequence=['#FF6B35', '#2EC4B6', '#004E89', '#7209B7'])
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', height=400)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.plotly_chart(ship_mode_cost_vs_speed(sm_kpis), use_container_width=True)

    # Revenue breakdown
    fig2 = px.pie(sm_kpis, values='total_sales', names='Ship Mode',
                  title='💰 Revenue Distribution by Ship Mode',
                  color_discrete_sequence=['#FF6B35', '#2EC4B6', '#004E89', '#7209B7'],
                  hole=0.4)
    fig2.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', height=400)
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.plotly_chart(lead_time_distribution(df), use_container_width=True)
    st.plotly_chart(lead_time_violin(df), use_container_width=True)

# ── Detailed Table ──
st.divider()
st.subheader("📋 Ship Mode Summary")
st.dataframe(
    sm_kpis, use_container_width=True, hide_index=True,
    column_config={
        "avg_lead_time": st.column_config.NumberColumn("Avg LT", format="%.1f"),
        "std_lead_time": st.column_config.NumberColumn("Std Dev", format="%.1f"),
        "delay_pct": st.column_config.ProgressColumn("Delay %", min_value=0, max_value=100),
        "total_sales": st.column_config.NumberColumn("Sales", format="$%.0f"),
        "total_profit": st.column_config.NumberColumn("Profit", format="$%.0f"),
        "total_cost": st.column_config.NumberColumn("Cost", format="$%.0f"),
        "profit_margin": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
    },
)
