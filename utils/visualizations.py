"""
Visualization Module
Creates Plotly charts for the Streamlit dashboard.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Consistent color palette
COLORS = {
    'primary': '#FF6B35',
    'secondary': '#004E89',
    'success': '#2EC4B6',
    'danger': '#E71D36',
    'warning': '#FF9F1C',
    'info': '#7209B7',
    'gradient': ['#FF6B35', '#FF9F1C', '#2EC4B6', '#004E89', '#7209B7'],
}

PLOTLY_TEMPLATE = 'plotly_dark'


def _apply_theme(fig, height=450):
    """Apply consistent dark theme to all charts."""
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=height,
        font=dict(family="Inter, sans-serif", size=12),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=40, r=40, t=60, b=40),
        title_font=dict(size=18, color='#FAFAFA'),
    )
    return fig


def bar_top_routes(route_df: pd.DataFrame, n: int = 10) -> go.Figure:
    """Horizontal bar chart of top N most efficient routes."""
    top = route_df.sort_values(by='avg_lead_time').head(n)
    top = top.sort_values(by='avg_lead_time', ascending=True)
    
    fig = px.bar(
        top,
        x='avg_lead_time',
        y='Route',
        orientation='h',
        title=f'🏆 Top {n} Most Efficient Routes',
        labels={'avg_lead_time': 'Avg Lead Time (days)', 'Route': ''},
        color='avg_lead_time',
        color_continuous_scale=['#2EC4B6', '#004E89'],
    )
    fig.update_coloraxes(showscale=False)
    fig.update_traces(
        texttemplate='%{x:.1f} days',
        textposition='outside',
        marker_line_width=0,
    )
    return _apply_theme(fig, height=max(350, n * 40))


def bar_worst_routes(route_df: pd.DataFrame, n: int = 10) -> go.Figure:
    """Horizontal bar chart of worst N routes."""
    worst = route_df.sort_values(by='avg_lead_time', ascending=False).head(n)
    worst = worst.sort_values(by='avg_lead_time', ascending=True)
    
    fig = px.bar(
        worst,
        x='avg_lead_time',
        y='Route',
        orientation='h',
        title=f'⚠️ Top {n} Slowest Routes',
        labels={'avg_lead_time': 'Avg Lead Time (days)', 'Route': ''},
        color='avg_lead_time',
        color_continuous_scale=['#FF9F1C', '#E71D36'],
    )
    fig.update_coloraxes(showscale=False)
    fig.update_traces(
        texttemplate='%{x:.1f} days',
        textposition='outside',
        marker_line_width=0,
    )
    return _apply_theme(fig, height=max(350, n * 40))


def delay_frequency_chart(route_df: pd.DataFrame, n: int = 15) -> go.Figure:
    """Bar chart showing delay percentage by route."""
    top_delays = route_df.sort_values(by='delay_pct', ascending=False).head(n)
    top_delays = top_delays.sort_values(by='delay_pct', ascending=True)
    
    fig = px.bar(
        top_delays,
        x='delay_pct',
        y='Route',
        orientation='h',
        title=f'🔴 Routes with Highest Delay Frequency',
        labels={'delay_pct': 'Delay %', 'Route': ''},
        color='delay_pct',
        color_continuous_scale=['#FF9F1C', '#E71D36'],
    )
    fig.update_coloraxes(showscale=False)
    fig.update_traces(
        texttemplate='%{x:.1f}%',
        textposition='outside',
        marker_line_width=0,
    )
    return _apply_theme(fig, height=max(350, n * 35))


def lead_time_distribution(df: pd.DataFrame) -> go.Figure:
    """Box plot of lead time distribution by ship mode."""
    fig = px.box(
        df,
        x='Ship Mode',
        y='Lead Time',
        color='Ship Mode',
        title='📦 Lead Time Distribution by Ship Mode',
        labels={'Lead Time': 'Lead Time (days)'},
        color_discrete_sequence=COLORS['gradient'],
    )
    return _apply_theme(fig)


def lead_time_violin(df: pd.DataFrame) -> go.Figure:
    """Violin plot of lead time by factory."""
    fig = px.violin(
        df,
        x='Factory',
        y='Lead Time',
        color='Factory',
        box=True,
        title='🏭 Lead Time Distribution by Factory',
        labels={'Lead Time': 'Lead Time (days)'},
        color_discrete_sequence=COLORS['gradient'],
    )
    return _apply_theme(fig, height=500)


def ship_mode_comparison(sm_df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing ship modes."""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Avg Lead Time (days)',
        x=sm_df['Ship Mode'],
        y=sm_df['avg_lead_time'],
        marker_color=COLORS['primary'],
        text=sm_df['avg_lead_time'].round(1),
        textposition='outside',
    ))
    
    fig.add_trace(go.Bar(
        name='Delay %',
        x=sm_df['Ship Mode'],
        y=sm_df['delay_pct'],
        marker_color=COLORS['danger'],
        text=sm_df['delay_pct'].round(1),
        textposition='outside',
    ))
    
    fig.update_layout(
        title='🚚 Ship Mode Performance Comparison',
        barmode='group',
        xaxis_title='Ship Mode',
        yaxis_title='Value',
    )
    return _apply_theme(fig)


def ship_mode_cost_vs_speed(sm_df: pd.DataFrame) -> go.Figure:
    """Scatter plot: cost vs delivery speed by ship mode."""
    fig = px.scatter(
        sm_df,
        x='avg_lead_time',
        y='total_cost',
        size='shipment_count',
        color='Ship Mode',
        title='💰 Cost vs Delivery Speed by Ship Mode',
        labels={
            'avg_lead_time': 'Avg Lead Time (days)',
            'total_cost': 'Total Cost ($)',
            'shipment_count': 'Shipments',
        },
        color_discrete_sequence=COLORS['gradient'],
        size_max=60,
    )
    return _apply_theme(fig)


def efficiency_score_scatter(route_df: pd.DataFrame) -> go.Figure:
    """Scatter plot of efficiency score vs shipment volume."""
    fig = px.scatter(
        route_df,
        x='shipment_count',
        y='efficiency_score',
        color='avg_risk_score',
        size='total_sales',
        hover_name='Route',
        title='📊 Route Efficiency vs Volume',
        labels={
            'shipment_count': 'Shipment Volume',
            'efficiency_score': 'Efficiency Score',
            'avg_risk_score': 'Risk Score',
            'total_sales': 'Sales ($)',
        },
        color_continuous_scale=['#2EC4B6', '#FF9F1C', '#E71D36'],
        size_max=40,
    )
    return _apply_theme(fig, height=500)


def monthly_trend(df: pd.DataFrame) -> go.Figure:
    """Line chart of monthly shipment volume and avg lead time."""
    monthly = df.groupby('Order Month').agg(
        shipments=('Order ID', 'count'),
        avg_lead_time=('Lead Time', 'mean'),
    ).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=monthly['Order Month'],
        y=monthly['shipments'],
        name='Shipments',
        marker_color=COLORS['secondary'],
        opacity=0.6,
        yaxis='y',
    ))
    
    fig.add_trace(go.Scatter(
        x=monthly['Order Month'],
        y=monthly['avg_lead_time'],
        name='Avg Lead Time',
        mode='lines+markers',
        marker_color=COLORS['primary'],
        line=dict(width=3),
        yaxis='y2',
    ))
    
    fig.update_layout(
        title='📈 Monthly Shipment Volume & Lead Time Trend',
        xaxis_title='Month',
        yaxis=dict(title='Shipments', side='left'),
        yaxis2=dict(title='Avg Lead Time (days)', side='right', overlaying='y'),
        legend=dict(x=0.01, y=0.99),
    )
    return _apply_theme(fig, height=400)


def factory_performance_radar(factory_df: pd.DataFrame) -> go.Figure:
    """Radar chart comparing factory performance."""
    categories = ['Avg Lead Time', 'Shipment Count', 'Delay %', 'Total Sales']
    
    fig = go.Figure()
    
    colors = COLORS['gradient']
    for i, (_, row) in enumerate(factory_df.iterrows()):
        # Normalize values to 0-1 for radar
        vals = [
            row['avg_lead_time'] / factory_df['avg_lead_time'].max() if factory_df['avg_lead_time'].max() > 0 else 0,
            row['shipment_count'] / factory_df['shipment_count'].max() if factory_df['shipment_count'].max() > 0 else 0,
            row['delay_pct'] / factory_df['delay_pct'].max() if factory_df['delay_pct'].max() > 0 else 0,
            row['total_sales'] / factory_df['total_sales'].max() if factory_df['total_sales'].max() > 0 else 0,
        ]
        vals.append(vals[0])  # close the polygon
        
        fig.add_trace(go.Scatterpolar(
            r=vals,
            theta=categories + [categories[0]],
            fill='toself',
            name=row['Factory'],
            line_color=colors[i % len(colors)],
            opacity=0.7,
        ))
    
    fig.update_layout(
        title='🏭 Factory Performance Comparison',
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1]),
            bgcolor='rgba(0,0,0,0)',
        ),
    )
    return _apply_theme(fig, height=500)


def delay_by_region(df: pd.DataFrame) -> go.Figure:
    """Bar chart of delay percentage by region."""
    region_delays = df.groupby('Region').agg(
        delay_pct=('Delayed', 'mean'),
        count=('Order ID', 'count'),
    ).reset_index()
    region_delays['delay_pct'] = (region_delays['delay_pct'] * 100).round(1)
    
    fig = px.bar(
        region_delays,
        x='Region',
        y='delay_pct',
        color='delay_pct',
        title='🌎 Delay Rate by Region',
        labels={'delay_pct': 'Delay %', 'Region': ''},
        color_continuous_scale=['#2EC4B6', '#FF9F1C', '#E71D36'],
        text='delay_pct',
    )
    fig.update_coloraxes(showscale=False)
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    return _apply_theme(fig)


def timeline_chart(df: pd.DataFrame, route: str) -> go.Figure:
    """Scatter timeline of lead times for a specific route."""
    route_data = df[df['Route'] == route].sort_values('Order Date')
    
    fig = px.scatter(
        route_data,
        x='Order Date',
        y='Lead Time',
        color='Delayed',
        color_discrete_map={True: COLORS['danger'], False: COLORS['success']},
        title=f'📅 Lead Time Timeline: {route}',
        labels={'Lead Time': 'Lead Time (days)', 'Order Date': 'Order Date'},
        hover_data=['Ship Mode', 'Product Name', 'Sales'],
    )
    
    # Add threshold line
    fig.add_hline(
        y=5, line_dash="dash", line_color=COLORS['warning'],
        annotation_text="Delay Threshold (5 days)",
        annotation_position="top right",
    )
    
    return _apply_theme(fig)
