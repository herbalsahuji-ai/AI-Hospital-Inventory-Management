import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")
DATA_DIR = os.path.join(BASE_DIR, "data")

FILES = {
    "inventory": "pharma_inventory_daily.csv",
    "daily_usage": "pharma_daily_usage.csv",
    "branch_master": "branch_master.csv",
    "medicine_master": "medicine_master.csv",
    "transfer_recommendations": "transfer_recommendations.csv",
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    for table, filename in FILES.items():
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            print(f"❌ Missing: {filename}")
            continue
        df = pd.read_csv(path)
        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"✓ '{table}' loaded ({len(df)} rows)")

    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transfers_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            Medicine_Name TEXT,
            From_Branch TEXT,
            To_Branch TEXT,
            Transfer_Quantity REAL,
            Status TEXT DEFAULT 'PENDING'
        )
    """)
    conn.commit()
    conn.close()
    print("\n✓ Database ready: pharma_trace.db")

if __name__ == "__main__":
    init_db()