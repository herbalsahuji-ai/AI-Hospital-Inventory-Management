import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")

def generate_transfer_recommendations():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM transfer_recommendations", conn)
    conn.close()

    df = df.rename(columns={
        "Source_Branch_ID": "From_Branch",
        "Destination_Branch_ID": "To_Branch",
        "Recommended_Transfer_Qty": "Transfer_Quantity",
    })
    return df

if __name__ == "__main__":
    print(generate_transfer_recommendations())