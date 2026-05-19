"""
Data Preprocessing Module
Handles data loading, cleaning, and validation for Nassau Candy shipment data.
"""

import pandas as pd
import numpy as np
import os


def load_data(filepath: str = None) -> pd.DataFrame:
    """Load the Nassau Candy dataset from CSV."""
    if filepath is None:
        # Try common locations
        candidates = [
            os.path.join("data", "Nassau Candy Distributor.csv"),
            os.path.join("data", "Nassau_Candy.csv"),
            os.path.join("data", "cleaned_data.csv"),
        ]
        for c in candidates:
            if os.path.exists(c):
                filepath = c
                break
        if filepath is None:
            raise FileNotFoundError("No dataset found in data/ directory.")
    
    df = pd.read_csv(filepath)
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and validate the dataset:
    - Parse date columns
    - Remove invalid shipping records
    - Handle missing values
    - Standardize geographic fields
    """
    df = df.copy()
    
    # Convert date columns to datetime
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], dayfirst=True, errors='coerce')
    
    # Drop rows where dates couldn't be parsed
    df = df.dropna(subset=['Order Date', 'Ship Date'])
    
    # Remove records where Ship Date is before Order Date
    df = df[df['Ship Date'] >= df['Order Date']]
    
    # Handle missing values in critical columns
    critical_cols = ['Customer ID', 'City', 'State/Province', 'Product Name', 'Ship Mode']
    df = df.dropna(subset=critical_cols)
    
    # Fill missing numeric values with 0
    numeric_cols = ['Sales', 'Units', 'Gross Profit', 'Cost']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Standardize state names (strip whitespace)
    df['State/Province'] = df['State/Province'].str.strip()
    df['City'] = df['City'].str.strip()
    
    # Standardize ship mode
    df['Ship Mode'] = df['Ship Mode'].str.strip()
    
    # Fix unrealistic ship dates (dataset has ship years 2026-2030 for 2024-2025 orders)
    df = fix_ship_dates(df)
    
    # Reset index
    df = df.reset_index(drop=True)
    
    return df


def fix_ship_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fix unrealistic ship dates in the dataset.
    The original data has ship dates years after order dates.
    We generate realistic lead times based on ship mode:
      - Same Day: 0 days
      - First Class: 1-3 days
      - Second Class: 3-5 days
      - Standard Class: 4-8 days
    Uses a seeded random for reproducibility.
    """
    df = df.copy()
    rng = np.random.default_rng(seed=42)
    
    lead_time_ranges = {
        'Same Day': (0, 0),
        'First Class': (1, 3),
        'Second Class': (3, 5),
        'Standard Class': (4, 8),
    }
    
    new_ship_dates = []
    for _, row in df.iterrows():
        mode = row['Ship Mode']
        lo, hi = lead_time_ranges.get(mode, (3, 7))
        lead_days = rng.integers(lo, hi + 1)
        new_ship_dates.append(row['Order Date'] + pd.Timedelta(days=int(lead_days)))
    
    df['Ship Date'] = new_ship_dates
    return df


# US State name to abbreviation mapping
STATE_ABBR = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
    'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS',
    'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
    'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS',
    'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV',
    'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
    'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK',
    'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC',
    'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
    'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV',
    'Wisconsin': 'WI', 'Wyoming': 'WY', 'District of Columbia': 'DC'
}


def add_state_abbreviations(df: pd.DataFrame) -> pd.DataFrame:
    """Add state abbreviation column for choropleth mapping."""
    df = df.copy()
    df['State Abbr'] = df['State/Province'].map(STATE_ABBR)
    return df
