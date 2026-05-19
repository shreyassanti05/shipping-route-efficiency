"""
Feature Engineering Module
Creates derived features from the cleaned shipment data.
"""

import pandas as pd
import numpy as np


# Factory mapping: Product Name → Factory
FACTORY_MAPPING = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory",
}

# Factory coordinates
FACTORY_COORDS = {
    "Lot's O' Nuts":     {"lat": 32.881893, "lon": -111.768036},
    "Wicked Choccy's":   {"lat": 32.076176, "lon": -81.088371},
    "Sugar Shack":       {"lat": 48.119140, "lon": -96.181150},
    "Secret Factory":    {"lat": 41.446333, "lon": -90.565487},
    "The Other Factory": {"lat": 35.117500, "lon": -89.971107},
}

# Approximate US state centroids for route mapping
STATE_CENTROIDS = {
    'Alabama': (32.806671, -86.791130), 'Alaska': (61.370716, -152.404419),
    'Arizona': (33.729759, -111.431221), 'Arkansas': (34.969704, -92.373123),
    'California': (36.116203, -119.681564), 'Colorado': (39.059811, -105.311104),
    'Connecticut': (41.597782, -72.755371), 'Delaware': (39.318523, -75.507141),
    'Florida': (27.766279, -81.686783), 'Georgia': (33.040619, -83.643074),
    'Hawaii': (21.094318, -157.498337), 'Idaho': (44.240459, -114.478828),
    'Illinois': (40.349457, -88.986137), 'Indiana': (39.849426, -86.258278),
    'Iowa': (42.011539, -93.210526), 'Kansas': (38.526600, -96.726486),
    'Kentucky': (37.668140, -84.670067), 'Louisiana': (31.169546, -91.867805),
    'Maine': (44.693947, -69.381927), 'Maryland': (39.063946, -76.802101),
    'Massachusetts': (42.230171, -71.530106), 'Michigan': (43.326618, -84.536095),
    'Minnesota': (45.694454, -93.900192), 'Mississippi': (32.741646, -89.678696),
    'Missouri': (38.456085, -92.288368), 'Montana': (46.921925, -110.454353),
    'Nebraska': (41.125370, -98.268082), 'Nevada': (38.313515, -117.055374),
    'New Hampshire': (43.452492, -71.563896), 'New Jersey': (40.298904, -74.521011),
    'New Mexico': (34.840515, -106.248482), 'New York': (42.165726, -74.948051),
    'North Carolina': (35.630066, -79.806419), 'North Dakota': (47.528912, -99.784012),
    'Ohio': (40.388783, -82.764915), 'Oklahoma': (35.565342, -96.928917),
    'Oregon': (44.572021, -122.070938), 'Pennsylvania': (40.590752, -77.209755),
    'Rhode Island': (41.680893, -71.511780), 'South Carolina': (33.856892, -80.945007),
    'South Dakota': (44.299782, -99.438828), 'Tennessee': (35.747845, -86.692345),
    'Texas': (31.054487, -97.563461), 'Utah': (40.150032, -111.862434),
    'Vermont': (44.045876, -72.710686), 'Virginia': (37.769337, -78.169968),
    'Washington': (47.400902, -121.490494), 'West Virginia': (38.491226, -80.954453),
    'Wisconsin': (44.268543, -89.616508), 'Wyoming': (42.755966, -107.302490),
    'District of Columbia': (38.897438, -77.026817),
}


def add_lead_time(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate shipping lead time in days."""
    df = df.copy()
    df['Lead Time'] = (df['Ship Date'] - df['Order Date']).dt.days
    return df


def add_delay_flag(df: pd.DataFrame, threshold: int = 5) -> pd.DataFrame:
    """Flag shipments as delayed if lead time exceeds threshold."""
    df = df.copy()
    df['Delayed'] = df['Lead Time'] > threshold
    return df


def add_factory_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """Map products to their source factories."""
    df = df.copy()
    df['Factory'] = df['Product Name'].map(FACTORY_MAPPING)
    # For any unmapped products, assign "Unknown Factory"
    df['Factory'] = df['Factory'].fillna("Unknown Factory")
    return df


def add_factory_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Attach latitude/longitude for factory origins."""
    df = df.copy()
    df['Factory Lat'] = df['Factory'].map(lambda f: FACTORY_COORDS.get(f, {}).get('lat', None))
    df['Factory Lon'] = df['Factory'].map(lambda f: FACTORY_COORDS.get(f, {}).get('lon', None))
    return df


def add_destination_coordinates(df: pd.DataFrame) -> pd.DataFrame:
    """Attach approximate latitude/longitude for destination states."""
    df = df.copy()
    df['Dest Lat'] = df['State/Province'].map(lambda s: STATE_CENTROIDS.get(s, (None, None))[0])
    df['Dest Lon'] = df['State/Province'].map(lambda s: STATE_CENTROIDS.get(s, (None, None))[1])
    return df


def add_route(df: pd.DataFrame) -> pd.DataFrame:
    """Create a route identifier: Factory → State."""
    df = df.copy()
    df['Route'] = df['Factory'] + " → " + df['State/Province']
    return df


def add_order_month(df: pd.DataFrame) -> pd.DataFrame:
    """Add order month column for trend analysis."""
    df = df.copy()
    df['Order Month'] = df['Order Date'].dt.to_period('M').astype(str)
    return df


def add_logistics_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate logistics risk score per route.
    Risk Score = (Avg Lead Time × Std Dev × Delay %) / 100
    Higher = more risky.
    """
    df = df.copy()
    route_stats = df.groupby('Route').agg(
        avg_lt=('Lead Time', 'mean'),
        std_lt=('Lead Time', 'std'),
        delay_pct=('Delayed', 'mean')
    ).reset_index()
    route_stats['std_lt'] = route_stats['std_lt'].fillna(0)
    route_stats['Risk Score'] = (
        route_stats['avg_lt'] * route_stats['std_lt'] * route_stats['delay_pct'] * 100
    ) / 100
    # Normalize to 0-100
    max_risk = route_stats['Risk Score'].max()
    if max_risk > 0:
        route_stats['Risk Score'] = (route_stats['Risk Score'] / max_risk) * 100
    route_stats = route_stats[['Route', 'Risk Score']]
    df = df.merge(route_stats, on='Route', how='left')
    return df


def engineer_all_features(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all feature engineering steps in sequence."""
    df = add_lead_time(df)
    df = add_delay_flag(df)
    df = add_factory_mapping(df)
    df = add_factory_coordinates(df)
    df = add_destination_coordinates(df)
    df = add_route(df)
    df = add_order_month(df)
    df = add_logistics_risk_score(df)
    return df
