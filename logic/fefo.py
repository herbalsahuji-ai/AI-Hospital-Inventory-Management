import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "pharma_trace.db")

def get_fefo(medicine_name=None, branch_id=None):
    conn = sqlite3.connect(DB_PATH)
    query = "SELECT * FROM inventory"
    conditions, params = [], []
    if medicine_name:
        conditions.append("Medicine_Name = ?")
        params.append(medicine_name)
    if branch_id:
        conditions.append("Branch_ID = ?")
        params.append(branch_id)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY FEFO_Priority ASC"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df