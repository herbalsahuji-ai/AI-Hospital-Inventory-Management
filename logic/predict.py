import os
import sqlite3
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")

def train_and_predict():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM daily_usage", conn)
    conn.close()

    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values(['Branch_ID', 'Medicine_Name', 'Date'])

    # Feature Engineering: Create Lag Features
    df['Lag_1'] = df.groupby(['Branch_ID', 'Medicine_Name'])['Used_Quantity'].shift(1)
    df['Lag_2'] = df.groupby(['Branch_ID', 'Medicine_Name'])['Used_Quantity'].shift(2)
    df['Lag_3'] = df.groupby(['Branch_ID', 'Medicine_Name'])['Used_Quantity'].shift(3)
    
    clean_df = df.dropna().copy()

    X = clean_df[['Lag_1', 'Lag_2', 'Lag_3']]
    y = clean_df['Used_Quantity']

    # Time-based Train/Test Split
    split_idx = int(len(clean_df) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

    # Train Random Forest Model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Calculate Evaluation Metrics (MAE & RMSE)
    y_pred = model.predict(X_test)
    mae = round(mean_absolute_error(y_test, y_pred), 2)
    rmse = round(np.sqrt(mean_squared_error(y_test, y_pred)), 2)

    # Predict Next Period Demand
    latest_features = clean_df.groupby(['Branch_ID', 'Medicine_Name']).last().reset_index()
    X_latest = latest_features[['Lag_1', 'Lag_2', 'Lag_3']]
    latest_features['Predicted_Daily_Demand'] = model.predict(X_latest).round(2)

    predictions = latest_features[['Branch_ID', 'Medicine_Name', 'Predicted_Daily_Demand']]
    
    return predictions, mae, rmse

if __name__ == "__main__":
    predictions, mae, rmse = train_and_predict()
    print(f"Model Evaluation -> MAE: {mae}, RMSE: {rmse}")
    print(predictions.head())