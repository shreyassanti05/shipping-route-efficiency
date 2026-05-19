# 🍬 Nassau Candy - Shipping Route Efficiency Analysis

## Overview

A comprehensive logistics intelligence dashboard analyzing factory-to-customer shipping routes for Nassau Candy Distributor. Built with Python, Streamlit, Plotly, and Scikit-learn.

## Features

- **📊 Overview Dashboard** — KPI cards, monthly trends, top/worst routes
- **🛤️ Route Efficiency** — Route benchmarking, efficiency scores, delay analysis
- **🗺️ Geographic Analysis** — US heatmaps, factory locations, bottleneck detection
- **🚚 Ship Mode Analysis** — Ship mode comparison, cost vs speed analysis
- **🔍 Route Drill-Down** — Order-level tracking, ML delay prediction, smart recommendations

## Setup

```bash
pip install -r requirements.txt
```

## Run Analysis Pipeline

```bash
python analysis_pipeline.py
```

## Launch Dashboard

```bash
streamlit run app.py
```

## Project Structure

```
shipping-route-efficiency/
├── data/                    # Dataset files
├── outputs/                 # Generated CSV reports
├── utils/                   # Core modules
│   ├── preprocessing.py     # Data cleaning
│   ├── feature_engineering.py # Feature creation
│   ├── kpi_calculations.py  # KPI metrics
│   ├── visualizations.py    # Plotly charts
│   ├── maps.py              # Geographic maps
│   └── ml_model.py          # ML delay prediction
├── pages/                   # Streamlit pages
├── app.py                   # Dashboard entry point
├── analysis_pipeline.py     # Batch analysis
└── requirements.txt
```

## Tech Stack

Python | Pandas | Plotly | Streamlit | Scikit-learn
