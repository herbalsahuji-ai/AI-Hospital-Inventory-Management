import os
import sqlite3
import pandas as pd
from functools import lru_cache

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")


@lru_cache(maxsize=1)
def load_daily_usage():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM daily_usage", conn)
    conn.close()
    df["Date"] = pd.to_datetime(df["Date"])
    return df


def get_monthly_usage(medicine_name=None, branch_id=None):
    df = load_daily_usage()
    if medicine_name:
        df = df[df["Medicine_Name"] == medicine_name]
    if branch_id:
        df = df[df["Branch_ID"] == branch_id]
    df = df.copy()
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    return df.groupby("Month")["Used_Quantity"].sum().reset_index()


def get_branch_monthly_consumption():
    df = load_daily_usage()
    latest_month = df["Date"].dt.to_period("M").max()
    df = df[df["Date"].dt.to_period("M") == latest_month]
    return df.groupby("Branch_ID")["Used_Quantity"].sum().reset_index()


def get_top_medicines_by_consumption(n=5):
    df = load_daily_usage()
    return (df.groupby("Medicine_Name")["Used_Quantity"].sum()
              .sort_values(ascending=False).head(n).reset_index())


def clear_reports_cache():
    load_daily_usage.cache_clear()