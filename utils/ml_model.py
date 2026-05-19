"""
ML Model Module - Delay prediction using Random Forest.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')


def prepare_features(df):
    """Prepare feature matrix for ML model."""
    feature_cols = ['Ship Mode', 'Region', 'Factory', 'Division', 'Units', 'Sales', 'Cost']
    ml_df = df[feature_cols + ['Delayed']].dropna().copy()
    
    encoders = {}
    cat_cols = ['Ship Mode', 'Region', 'Factory', 'Division']
    for col in cat_cols:
        le = LabelEncoder()
        ml_df[col] = le.fit_transform(ml_df[col].astype(str))
        encoders[col] = le
    
    X = ml_df[feature_cols]
    y = ml_df['Delayed'].astype(int)
    return X, y, encoders


def train_delay_model(df):
    """Train a Random Forest classifier to predict shipment delays."""
    X, y, encoders = prepare_features(df)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    
    feature_importance = pd.DataFrame({
        'Feature': X.columns, 'Importance': model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    return {
        'model': model, 'encoders': encoders, 'accuracy': accuracy,
        'report': report, 'feature_importance': feature_importance,
        'features': list(X.columns),
    }


def predict_delay(model_info, ship_mode, region, factory, division, units, sales, cost):
    """Predict if a shipment will be delayed."""
    model = model_info['model']
    encoders = model_info['encoders']
    
    encoded = {}
    for col, val in [('Ship Mode', ship_mode), ('Region', region), ('Factory', factory), ('Division', division)]:
        le = encoders[col]
        if val in le.classes_:
            encoded[col] = le.transform([val])[0]
        else:
            encoded[col] = 0
    
    X = pd.DataFrame([{
        'Ship Mode': encoded['Ship Mode'], 'Region': encoded['Region'],
        'Factory': encoded['Factory'], 'Division': encoded['Division'],
        'Units': units, 'Sales': sales, 'Cost': cost,
    }])
    
    prob = model.predict_proba(X)[0]
    prediction = model.predict(X)[0]
    return {'delayed': bool(prediction), 'probability': float(prob[1]),
            'confidence': float(max(prob))}


def smart_route_recommendation(df, state, product_name=None):
    """Recommend best shipping mode and route for a destination state."""
    state_data = df[df['State/Province'] == state]
    if product_name:
        state_data = state_data[state_data['Product Name'] == product_name]
    if len(state_data) == 0:
        return None
    
    sm_perf = state_data.groupby('Ship Mode').agg(
        avg_lt=('Lead Time', 'mean'), delay_pct=('Delayed', 'mean'), count=('Order ID', 'count'),
    ).reset_index()
    best_mode = sm_perf.loc[sm_perf['avg_lt'].idxmin()]
    
    route_perf = state_data.groupby('Route').agg(
        avg_lt=('Lead Time', 'mean'), delay_pct=('Delayed', 'mean'), count=('Order ID', 'count'),
    ).reset_index()
    best_route = route_perf.loc[route_perf['avg_lt'].idxmin()]
    
    return {
        'best_ship_mode': best_mode['Ship Mode'],
        'best_mode_avg_lt': round(best_mode['avg_lt'], 1),
        'best_mode_delay_pct': round(best_mode['delay_pct'] * 100, 1),
        'best_route': best_route['Route'],
        'best_route_avg_lt': round(best_route['avg_lt'], 1),
        'best_route_delay_pct': round(best_route['delay_pct'] * 100, 1),
    }
