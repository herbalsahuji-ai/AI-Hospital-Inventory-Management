import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")

def get_stockout_risk(branch_id=None):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    df["Date"] = pd.to_datetime(df["Date"])
    if branch_id:
        df = df[df["Branch_ID"] == branch_id]

    # latest snapshot per branch+medicine (sum across batches)
    latest_date = df.groupby(["Branch_ID", "Medicine_Name"])["Date"].transform("max")
    df = df[df["Date"] == latest_date]

    agg = df.groupby(["Branch_ID", "Medicine_Name"]).agg(
        Closing_Stock=("Closing_Stock", "sum"),
        Minimum_Stock_Level=("Minimum_Stock_Level", "first"),
        Unit_Price=("Unit_Price", "first"),
        Low_Stock=("Low_Stock", "first"),
        Stockout_Risk=("Stockout_Risk", "first"),
    ).reset_index()

    # normalize to "HIGH RISK" style used by status_pill/theme.py
    agg["Stockout_Risk"] = agg["Stockout_Risk"].apply(
        lambda r: f"{r} RISK" if r in ("LOW", "MEDIUM", "HIGH") else r
    )
    return agg

if __name__ == "__main__":
    print(get_stockout_risk().head(10))