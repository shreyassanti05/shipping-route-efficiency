"""
KPI Calculations Module
Computes Key Performance Indicators for routes, states, ship modes, and overall.
"""

import pandas as pd
import numpy as np


def route_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate KPIs per route:
    - Average lead time
    - Std deviation
    - Shipment count
    - Delay percentage
    - Efficiency score
    - Total sales & profit
    """
    route_analysis = df.groupby('Route').agg(
        avg_lead_time=('Lead Time', 'mean'),
        std_lead_time=('Lead Time', 'std'),
        shipment_count=('Order ID', 'count'),
        delay_pct=('Delayed', 'mean'),
        total_sales=('Sales', 'sum'),
        total_profit=('Gross Profit', 'sum'),
        avg_risk_score=('Risk Score', 'mean'),
    ).reset_index()
    
    route_analysis['std_lead_time'] = route_analysis['std_lead_time'].fillna(0)
    route_analysis['delay_pct'] = route_analysis['delay_pct'] * 100
    
    # Efficiency Score: 100 - (avg / max) * 100
    max_lt = route_analysis['avg_lead_time'].max()
    if max_lt > 0:
        route_analysis['efficiency_score'] = 100 - (route_analysis['avg_lead_time'] / max_lt) * 100
    else:
        route_analysis['efficiency_score'] = 100.0
    
    # Round values
    for col in ['avg_lead_time', 'std_lead_time', 'delay_pct', 'efficiency_score',
                'total_sales', 'total_profit', 'avg_risk_score']:
        route_analysis[col] = route_analysis[col].round(2)
    
    return route_analysis


def state_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate KPIs per state:
    - Average lead time
    - Shipment count
    - Delay percentage
    - Total sales
    """
    state_analysis = df.groupby(['State/Province', 'State Abbr']).agg(
        avg_lead_time=('Lead Time', 'mean'),
        shipment_count=('Order ID', 'count'),
        delay_pct=('Delayed', 'mean'),
        total_sales=('Sales', 'sum'),
        total_profit=('Gross Profit', 'sum'),
    ).reset_index()
    
    state_analysis['delay_pct'] = state_analysis['delay_pct'] * 100
    
    for col in ['avg_lead_time', 'delay_pct', 'total_sales', 'total_profit']:
        state_analysis[col] = state_analysis[col].round(2)
    
    return state_analysis


def ship_mode_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate KPIs per ship mode:
    - Average lead time
    - Shipment count
    - Delay percentage
    - Total sales, profit, cost
    """
    sm_analysis = df.groupby('Ship Mode').agg(
        avg_lead_time=('Lead Time', 'mean'),
        std_lead_time=('Lead Time', 'std'),
        shipment_count=('Order ID', 'count'),
        delay_pct=('Delayed', 'mean'),
        total_sales=('Sales', 'sum'),
        total_profit=('Gross Profit', 'sum'),
        total_cost=('Cost', 'sum'),
    ).reset_index()
    
    sm_analysis['delay_pct'] = sm_analysis['delay_pct'] * 100
    sm_analysis['std_lead_time'] = sm_analysis['std_lead_time'].fillna(0)
    sm_analysis['profit_margin'] = (
        (sm_analysis['total_profit'] / sm_analysis['total_sales']) * 100
    ).round(2)
    
    for col in ['avg_lead_time', 'std_lead_time', 'delay_pct',
                'total_sales', 'total_profit', 'total_cost']:
        sm_analysis[col] = sm_analysis[col].round(2)
    
    return sm_analysis


def factory_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate KPIs per factory."""
    factory_analysis = df.groupby('Factory').agg(
        avg_lead_time=('Lead Time', 'mean'),
        shipment_count=('Order ID', 'count'),
        delay_pct=('Delayed', 'mean'),
        total_sales=('Sales', 'sum'),
        total_profit=('Gross Profit', 'sum'),
    ).reset_index()
    
    factory_analysis['delay_pct'] = factory_analysis['delay_pct'] * 100
    
    for col in ['avg_lead_time', 'delay_pct', 'total_sales', 'total_profit']:
        factory_analysis[col] = factory_analysis[col].round(2)
    
    return factory_analysis


def overall_kpis(df: pd.DataFrame) -> dict:
    """Calculate dashboard-level summary KPIs."""
    return {
        'total_orders': int(df['Order ID'].nunique()),
        'total_shipments': len(df),
        'avg_lead_time': round(df['Lead Time'].mean(), 1),
        'median_lead_time': round(df['Lead Time'].median(), 1),
        'delay_pct': round(df['Delayed'].mean() * 100, 1),
        'total_sales': round(df['Sales'].sum(), 2),
        'total_profit': round(df['Gross Profit'].sum(), 2),
        'total_cost': round(df['Cost'].sum(), 2),
        'unique_routes': df['Route'].nunique(),
        'unique_states': df['State/Province'].nunique(),
        'unique_factories': df['Factory'].nunique(),
    }


def best_routes(route_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Get top N most efficient routes (lowest avg lead time)."""
    return route_df.sort_values(by='avg_lead_time').head(n)


def worst_routes(route_df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Get top N least efficient routes (highest avg lead time)."""
    return route_df.sort_values(by='avg_lead_time', ascending=False).head(n)
