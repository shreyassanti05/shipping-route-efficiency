"""
Maps Module - Geographic visualizations using Plotly.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.feature_engineering import FACTORY_COORDS

PLOTLY_TEMPLATE = 'plotly_dark'

def _apply_map_theme(fig, height=550):
    fig.update_layout(
        template=PLOTLY_TEMPLATE, height=height,
        font=dict(family="Inter, sans-serif", size=12),
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=60, b=0),
        title_font=dict(size=18, color='#FAFAFA'),
    )
    return fig

GEO_STYLE = dict(bgcolor='rgba(0,0,0,0)', lakecolor='rgba(0,0,0,0)',
                  landcolor='#1A1F2E', showlakes=True, showland=True)

def us_heatmap(state_df):
    fig = px.choropleth(state_df, locations='State Abbr', locationmode='USA-states',
        color='avg_lead_time', scope='usa', title='🗺️ Average Shipping Lead Time by State',
        labels={'avg_lead_time': 'Avg Lead Time (days)'},
        color_continuous_scale=['#2EC4B6', '#FF9F1C', '#E71D36'],
        hover_data={'State/Province': True, 'shipment_count': True, 'delay_pct': True})
    fig.update_geos(**GEO_STYLE)
    return _apply_map_theme(fig)

def delay_heatmap(state_df):
    fig = px.choropleth(state_df, locations='State Abbr', locationmode='USA-states',
        color='delay_pct', scope='usa', title='🔴 Shipment Delay Rate by State',
        labels={'delay_pct': 'Delay %'},
        color_continuous_scale=['#2EC4B6', '#FF9F1C', '#E71D36'],
        hover_data={'State/Province': True, 'shipment_count': True, 'avg_lead_time': ':.1f'})
    fig.update_geos(**GEO_STYLE)
    return _apply_map_theme(fig)

def factory_locations_map():
    factories = pd.DataFrame([
        {'Factory': n, 'lat': c['lat'], 'lon': c['lon']} for n, c in FACTORY_COORDS.items()
    ])
    fig = px.scatter_geo(factories, lat='lat', lon='lon', text='Factory',
        title='🏭 Factory Locations', scope='usa')
    fig.update_traces(marker=dict(size=14, color='#FF6B35', line=dict(width=2, color='white')),
        textposition='top center', textfont=dict(size=11, color='#FAFAFA'))
    fig.update_geos(**GEO_STYLE)
    return _apply_map_theme(fig)

def factory_to_state_routes_map(df, top_n=20):
    route_stats = df.groupby(['Factory', 'State/Province']).agg(
        count=('Order ID', 'count'), avg_lt=('Lead Time', 'mean'),
        factory_lat=('Factory Lat', 'first'), factory_lon=('Factory Lon', 'first'),
        dest_lat=('Dest Lat', 'first'), dest_lon=('Dest Lon', 'first'),
    ).reset_index().sort_values('count', ascending=False).head(top_n)
    route_stats = route_stats.dropna(subset=['factory_lat', 'factory_lon', 'dest_lat', 'dest_lon'])
    
    fig = go.Figure()
    max_lt = route_stats['avg_lt'].max()
    min_lt = route_stats['avg_lt'].min()
    for _, row in route_stats.iterrows():
        norm = (row['avg_lt'] - min_lt) / (max_lt - min_lt) if max_lt > min_lt else 0.5
        r, g, b = int(46+norm*185), int(196-norm*167), int(182-norm*128)
        fig.add_trace(go.Scattergeo(
            lon=[row['factory_lon'], row['dest_lon']], lat=[row['factory_lat'], row['dest_lat']],
            mode='lines', line=dict(width=max(1, row['count']/route_stats['count'].max()*5), color=f'rgb({r},{g},{b})'),
            opacity=0.7, showlegend=False,
            hovertemplate=f"<b>{row['Factory']} → {row['State/Province']}</b><br>Shipments: {row['count']}<br>Avg LT: {row['avg_lt']:.1f}d<extra></extra>",
        ))
    factories = pd.DataFrame([{'Factory': n, 'lat': c['lat'], 'lon': c['lon']} for n, c in FACTORY_COORDS.items()])
    fig.add_trace(go.Scattergeo(lon=factories['lon'], lat=factories['lat'], text=factories['Factory'],
        mode='markers+text', marker=dict(size=12, color='#FF6B35', line=dict(width=2, color='white'), symbol='star'),
        textposition='top center', textfont=dict(size=10, color='#FAFAFA'), name='Factories'))
    fig.update_layout(title=f'🗺️ Top {top_n} Shipping Routes', geo=dict(scope='usa', **GEO_STYLE))
    return _apply_map_theme(fig, 600)

def bottleneck_map(state_df, threshold_pct=50):
    sdf = state_df.copy()
    sdf['is_bottleneck'] = sdf['delay_pct'] >= threshold_pct
    fig = px.choropleth(sdf, locations='State Abbr', locationmode='USA-states',
        color='is_bottleneck', scope='usa',
        title=f'🚨 Logistics Bottlenecks (Delay ≥ {threshold_pct}%)',
        color_discrete_map={True: '#E71D36', False: '#1A1F2E'},
        hover_data={'State/Province': True, 'delay_pct': ':.1f', 'shipment_count': True})
    fig.update_geos(**GEO_STYLE)
    fig.update_layout(showlegend=False)
    return _apply_map_theme(fig)

def shipment_volume_map(state_df):
    fig = px.choropleth(state_df, locations='State Abbr', locationmode='USA-states',
        color='shipment_count', scope='usa', title='📦 Shipment Volume by State',
        labels={'shipment_count': 'Shipments'},
        color_continuous_scale=['#004E89', '#FF6B35'],
        hover_data={'State/Province': True, 'avg_lead_time': ':.1f'})
    fig.update_geos(**GEO_STYLE)
    return _apply_map_theme(fig)
