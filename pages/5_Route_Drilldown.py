"""
Page 5: Route Drill-Down
Deep-dive into specific routes with ML-powered insights.
"""
import streamlit as st
import pandas as pd
from utils.kpi_calculations import route_kpis
from utils.visualizations import timeline_chart
from utils.ml_model import train_delay_model, predict_delay, smart_route_recommendation

df = st.session_state.get('filtered_df', pd.DataFrame())
lt_threshold = st.session_state.get('lt_threshold', 5)
if df.empty:
    st.warning("No data available. Please adjust filters.")
    st.stop()

st.title("🔍 Route Drill-Down & AI Insights")
st.caption("Deep analysis of individual routes with ML-powered delay prediction")

# ── Route Selector ──
routes = sorted(df['Route'].unique().tolist())
selected_route = st.selectbox("Select a Route", routes, index=0)

route_data = df[df['Route'] == selected_route]

# ── Route Statistics ──
st.subheader(f"📊 Route: {selected_route}")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Shipments", f"{len(route_data):,}")
c2.metric("Avg Lead Time", f"{route_data['Lead Time'].mean():.1f} days")
c3.metric("Median LT", f"{route_data['Lead Time'].median():.1f} days")
c4.metric("Delay Rate", f"{route_data['Delayed'].mean() * 100:.1f}%")
avg_risk = route_data['Risk Score'].mean()
c5.metric("Risk Score", f"{avg_risk:.1f}/100")

st.divider()

# ── Timeline Chart ──
st.plotly_chart(timeline_chart(df, selected_route), use_container_width=True)

# ── Order-Level Detail Table ──
st.subheader("📋 Order-Level Shipment Details")
display_cols = ['Order ID', 'Order Date', 'Ship Date', 'Lead Time', 'Ship Mode',
                'Product Name', 'City', 'Sales', 'Units', 'Delayed']
available_cols = [c for c in display_cols if c in route_data.columns]
st.dataframe(
    route_data[available_cols].sort_values('Order Date', ascending=False),
    use_container_width=True, hide_index=True, height=400,
    column_config={
        "Lead Time": st.column_config.NumberColumn("Lead Time", format="%d days"),
        "Sales": st.column_config.NumberColumn("Sales", format="$%.2f"),
        "Delayed": st.column_config.CheckboxColumn("Delayed"),
    },
)

st.divider()

# ── AI Features ──
st.subheader("🤖 AI-Powered Insights")

tab1, tab2 = st.tabs(["🔮 Delay Prediction", "🧭 Smart Recommendations"])

with tab1:
    st.markdown("##### Predict if a new shipment on this route will be delayed")

    with st.form("predict_form"):
        pc1, pc2 = st.columns(2)
        with pc1:
            p_ship_mode = st.selectbox("Ship Mode", df['Ship Mode'].unique().tolist())
            p_division = st.selectbox("Division", df['Division'].unique().tolist())
            p_units = st.number_input("Units", min_value=1, max_value=100, value=5)
        with pc2:
            p_region = st.selectbox("Region", df['Region'].unique().tolist())
            p_sales = st.number_input("Sales ($)", min_value=0.0, value=50.0, step=5.0)
            p_cost = st.number_input("Cost ($)", min_value=0.0, value=25.0, step=5.0)

        submitted = st.form_submit_button("🔮 Predict Delay", use_container_width=True)

    if submitted:
        with st.spinner("Training ML model..."):
            model_info = train_delay_model(df)

        factory = route_data['Factory'].mode().iloc[0] if len(route_data) > 0 else df['Factory'].mode().iloc[0]
        result = predict_delay(model_info, p_ship_mode, p_region, factory,
                               p_division, p_units, p_sales, p_cost)

        st.divider()
        rc1, rc2, rc3 = st.columns(3)
        if result['delayed']:
            rc1.error(f"⚠️ **DELAY PREDICTED**")
        else:
            rc1.success(f"✅ **ON-TIME PREDICTED**")
        rc2.metric("Delay Probability", f"{result['probability'] * 100:.1f}%")
        rc3.metric("Model Confidence", f"{result['confidence'] * 100:.1f}%")

        st.markdown(f"**Model Accuracy:** {model_info['accuracy'] * 100:.1f}%")

        # Feature importance
        st.markdown("##### Feature Importance")
        import plotly.express as px
        fi = model_info['feature_importance']
        fig = px.bar(fi, x='Importance', y='Feature', orientation='h',
                     color='Importance', color_continuous_scale=['#004E89', '#FF6B35'],
                     title='🧠 What drives delay predictions?')
        fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                          plot_bgcolor='rgba(0,0,0,0)', height=350, showlegend=False)
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("##### Best shipping options for selected destinations")

    rec_state = st.selectbox("Destination State",
        sorted(df['State/Province'].unique().tolist()),
        index=0, key="rec_state")

    rec = smart_route_recommendation(df, rec_state)
    if rec:
        st.success("✅ Recommendations found!")
        rc1, rc2 = st.columns(2)
        with rc1:
            st.markdown("##### 🚚 Best Ship Mode")
            st.metric("Mode", rec['best_ship_mode'])
            st.metric("Avg Lead Time", f"{rec['best_mode_avg_lt']} days")
            st.metric("Delay Rate", f"{rec['best_mode_delay_pct']}%")
        with rc2:
            st.markdown("##### 🛤️ Best Route")
            st.metric("Route", rec['best_route'])
            st.metric("Avg Lead Time", f"{rec['best_route_avg_lt']} days")
            st.metric("Delay Rate", f"{rec['best_route_delay_pct']}%")
    else:
        st.warning("No data available for this state.")
