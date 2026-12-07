# 🏥 MediFlow-AI: Pharmaceutical Inventory & Supply Chain Optimization Engine

**MediFlow-AI** (Pharma Trace AI) is an intelligent, database-backed inventory management and supply chain rebalancing system. It prevents critical drug stockouts through predictive demand forecasting, minimizes pharmaceutical waste via First-Expired, First-Out (FEFO) batch prioritization, and automates inter-branch inventory transfers.

---

## 🌟 Key Features

* **Executive Healthcare Dashboard:** Modern dashboard interface showing live KPI metrics (High-Risk Alerts, Batches Near Expiry, Pending Transfers, and Stock Values).
* **Stockout Risk Engine:** Predicts daily drug demand using historical moving average calculations and computes **Days of Stock** to flag items at risk of depletion.
* **FEFO Batch Dispatcher:** Prioritizes stock dispatching based on exact batch expiration dates to avoid expired medicine write-offs.
* **Automated Inter-Branch Transfers:** Algorithmically pairs branches facing stock deficits with surplus branches to rebalance supply without extra procurement costs.
* **SQLite Database Integration:** Dynamic transaction logging and audit trailing stored in `pharma_trace.db`.

---

## 🏗️ System Architecture

```text
MediFlow-AI/
│── data/                         # CSV Inventory & Usage Snapshots
│   ├── pharma_inventory_daily.csv
│   └── pharma_daily_usage.csv
│── logic/                        # Core Computational Backend Modules
│   ├── fefo.py                   # FEFO Priority Dispatching Engine
│   ├── expiry.py                 # Batch Expiry Risk Classification
│   ├── predict.py                # Moving Average Demand Forecaster
│   ├── stockout.py               # Stockout & Depletion Calculation
│   └── transfer.py              # Inter-Branch Rebalancing Engine
│── app.py                        # Streamlit Custom Dashboard Interface
│── main.py                       # CLI Execution Controller
│── setup_db.py                   # SQLite Database Seeder & Schema Builder
└── pharma_trace.db               # SQLite Database File