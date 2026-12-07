import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")

def get_expiry_risk(branch_id=None):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    df["Date"] = pd.to_datetime(df["Date"])
    df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"])

    if branch_id:
        df = df[df["Branch_ID"] == branch_id]

    # latest snapshot per branch+batch
    df = df.sort_values("Date").groupby(["Branch_ID", "Batch_ID"]).last().reset_index()

    df = df.rename(columns={"Expiry_Status": "Calculated_Expiry_Status"})
    return df[["Medicine_Name", "Branch_ID", "Batch_ID", "Closing_Stock",
               "Expiry_Date", "Days_To_Expiry", "Calculated_Expiry_Status", "FEFO_Priority"]]

if __name__ == "__main__":
    print(get_expiry_risk("BR001").head(10))