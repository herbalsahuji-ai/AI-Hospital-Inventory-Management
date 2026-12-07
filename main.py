import sys
import os

# Add logic directory to python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'logic'))

from fefo import get_fefo
from expiry import get_expiry_risk
from predict import predict_daily_demand
from stockout import get_stockout_risk
from transfer import generate_transfer_recommendations

def run_mediflow_summary():
    print("=" * 60)
    print("           MEDIFLOW-AI INVENTORY ENGINE SUMMARY           ")
    print("=" * 60)

    print("\n[1] HIGH RISK STOCKOUT ALERTS")
    print("-" * 40)
    stockouts = get_stockout_risk()
    high_risk = stockouts[stockouts["Stockout_Risk"] == "HIGH RISK"]
    if high_risk.empty:
        print("No immediate stockout risks detected.")
    else:
        print(high_risk.to_string(index=False))

    print("\n[2] RECOMMENDED INTER-BRANCH TRANSFERS")
    print("-" * 40)
    transfers = generate_transfer_recommendations()
    if transfers.empty:
        print("No stock transfers needed.")
    else:
        print(transfers.to_string(index=False))

    print("\n[3] EXPIRY RISK SUMMARY (CRITICAL & NEAR EXPIRY)")
    print("-" * 40)
    expiry = get_expiry_risk()
    at_risk = expiry[expiry["Calculated_Expiry_Status"].isin(["EXPIRED", "CRITICAL", "NEAR EXPIRY"])]
    print(at_risk.head(10).to_string(index=False))

if __name__ == "__main__":
    run_mediflow_summary()