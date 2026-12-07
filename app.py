# app.py
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys, os
import sqlite3
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'logic'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from stockout import get_stockout_risk
from expiry import get_expiry_risk
from fefo import get_fefo
from predict import train_and_predict
from transfer import generate_transfer_recommendations
from reports import get_monthly_usage, get_branch_monthly_consumption, get_top_medicines_by_consumption

from pt_theme import (
    inject_css, page_header, kpi_card, status_pill, alert_row,
    panel_start, panel_end, TEAL, RED, ORANGE, BLUE, PURPLE, GREEN,
    BG_CARD, BORDER, TEXT_MUTED
)

st.set_page_config(page_title="Pharma Trace AI", layout="wide", initial_sidebar_state="expanded")
inject_css()

# ---------------- Session / role state ----------------
if "role" not in st.session_state:
    st.session_state.role = "Admin"
if "assigned_branch" not in st.session_state:
    st.session_state.assigned_branch = "BR001"

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:18px;">
        <div style="background:{TEAL};color:#000;font-weight:800;border-radius:8px;
                    width:38px;height:38px;display:flex;align-items:center;justify-content:center;">Rx</div>
        <div>
            <div style="font-weight:700;font-size:1.05rem;">Pharma Trace</div>
            <div style="color:{TEAL};font-size:0.72rem;font-family:monospace;">AI v1.0</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**👤 User Profile**")
    role_selection = st.selectbox("Select Role", ["Admin", "Branch Staff"],
                                   index=0 if st.session_state.role == "Admin" else 1)
    st.session_state.role = role_selection

    if role_selection == "Branch Staff":
        branch_selection = st.selectbox("Assigned Branch", ["BR001", "BR002", "BR003", "BR004"])
        st.session_state.assigned_branch = branch_selection
        st.info(f"Viewing as Staff: {branch_selection}")
    else:
        st.success("Viewing as Admin (All Branches)")

    st.markdown("---")
    
    # Sidebar navigation with icons
    nav_options = ["🏠 Overview", "📦 Inventory", "⏳ Expiry", "🤖 AI Prediction", "🔀 Transfer", "📊 Reports"]
    page_selection = st.radio("nav", nav_options, label_visibility="collapsed")
    page = page_selection.split(" ", 1)[1]  # strip icon before matching page logic

    st.markdown("<br>" * 4, unsafe_allow_html=True)
    st.markdown(f"""
    <div style="border-top:1px solid {BORDER};padding-top:14px;">
        <div style="color:{TEXT_MUTED};font-size:0.72rem;letter-spacing:.05em;">SYSTEM STATUS</div>
        <div style="color:{GREEN};font-size:0.85rem;">● All systems operational</div>
        <div style="color:{TEXT_MUTED};font-size:0.75rem;">Last sync: just now</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- Load real data ----------------
stockout_df = get_stockout_risk()
expiry_df = get_expiry_risk()

# Apply branch scoping for Branch Staff role
if st.session_state.role == "Branch Staff":
    b = st.session_state.assigned_branch
    stockout_df = stockout_df[stockout_df["Branch_ID"] == b]
    expiry_df = expiry_df[expiry_df["Branch_ID"] == b]

# ---------------- Derived KPI numbers ----------------
total_medicines = stockout_df["Medicine_Name"].nunique()
low_stock_items = stockout_df["Stockout_Risk"].isin(["HIGH RISK", "MEDIUM RISK"]).sum()
near_expiry = expiry_df["Calculated_Expiry_Status"].isin(["NEAR EXPIRY", "EXPIRED"]).sum()
total_stock_units = int(stockout_df["Closing_Stock"].sum())
critical_count = (expiry_df["Calculated_Expiry_Status"] == "EXPIRED").sum()
expiry_alerts = expiry_df["Calculated_Expiry_Status"].isin(["NEAR EXPIRY", "EXPIRED"]).sum()

# ================================================================
#  OVERVIEW
# ================================================================
if page == "Overview":
    page_header("Overview", "Hospital Inventory System", critical_count, expiry_alerts)

    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("TOTAL MEDICINES", total_medicines, "across monitored branches", TEAL)
    with c2: kpi_card("LOW STOCK ITEMS", low_stock_items, "high/medium stockout risk", RED)
    with c3: kpi_card("NEAR EXPIRY", near_expiry, "near-expiry + expired batches", ORANGE)
    with c4: kpi_card("TOTAL STOCK UNITS", f"{total_stock_units:,}", "all monitored branches", BLUE)

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.1, 1])

    with left:
        panel_start("System Alerts", "Real-time monitoring")

        high_risk = stockout_df[stockout_df["Stockout_Risk"] == "HIGH RISK"]
        if not high_risk.empty:
            names = ", ".join(f"{r.Medicine_Name} ({r.Branch_ID})" for r in high_risk.itertuples())
            alert_row("⚠️", f"{len(high_risk)} medicines may stock-out soon — {names}", "critical")
        else:
            alert_row("✓", "No high-risk stockouts detected", "success")

        n_near = expiry_df["Calculated_Expiry_Status"].isin(["NEAR EXPIRY", "EXPIRED"]).sum()
        if n_near:
            alert_row("!", f"{n_near} batches are NEAR EXPIRY or EXPIRED — FEFO protocol active", "warning")

        n_medium = (stockout_df["Stockout_Risk"] == "MEDIUM RISK").sum()
        if n_medium:
            alert_row("!", f"{n_medium} medicines at medium stockout risk", "warning")

        transfers = generate_transfer_recommendations()
        if not transfers.empty:
            alert_row("ℹ️", f"{len(transfers)} transfer recommendations available — review Transfer page", "info")
        else:
            alert_row("ℹ️", "No transfer recommendations right now", "info")

        alert_row("✓", "AI demand prediction model is up to date", "success")
        panel_end()

    with right:
        panel_start("Branch Stock Overview", "Current stock by branch")
        branch_stock = stockout_df.groupby("Branch_ID")["Closing_Stock"].sum().reset_index()
        colors = [TEAL, BLUE, PURPLE, ORANGE, RED][:len(branch_stock)]
        fig = go.Figure(go.Bar(
            x=branch_stock["Branch_ID"], y=branch_stock["Closing_Stock"],
            marker_color=colors, text=branch_stock["Closing_Stock"].round(0), textposition="outside"
        ))
        fig.update_layout(
            height=280, plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
            font_color="#e6e9ef", margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, showticklabels=False)
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        panel_end()

    panel_start("Medicine Consumption Trend — Top Medicines")
    top_meds_df = get_top_medicines_by_consumption(3)
    top_meds = top_meds_df["Medicine_Name"].tolist()
    cols = st.columns(len(top_meds)) if top_meds else []
    palette = [TEAL, RED, BLUE]
    for i, med in enumerate(top_meds):
        hist = get_monthly_usage(medicine_name=med)
        with cols[i]:
            st.markdown(f"**{med}**", unsafe_allow_html=True)
            fig = go.Figure(go.Scatter(
                x=hist["Month"], y=hist["Used_Quantity"], mode="lines+markers",
                line=dict(color=palette[i], width=2), fill="tozeroy",
                fillcolor=palette[i] + "22"
            ))
            fig.update_layout(
                height=160, plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(gridcolor=BORDER, color=TEXT_MUTED, showticklabels=False),
                yaxis=dict(visible=False)
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    panel_end()

# ================================================================
#  INVENTORY
# ================================================================
elif page == "Inventory":
    page_header("Inventory", "Hospital Inventory System", critical_count, expiry_alerts)
    st.markdown("### 📦 Inventory Management")
    st.caption("Search, filter and monitor all medicine stock levels")
    inv = stockout_df.copy()  # has Minimum_Stock_Level, Unit_Price, Stockout_Risk
    inv = inv.merge(
        expiry_df[["Medicine_Name", "Branch_ID", "Batch_ID", "Expiry_Date"]],
        on=["Medicine_Name", "Branch_ID"], how="left"
    )
    c1, c2 = st.columns([3, 1])
    with c1:
        search = st.text_input("search", placeholder="Search medicine...", label_visibility="collapsed")
    with c2:
        branches = ["All"] + sorted(inv["Branch_ID"].unique().tolist())
        branch_filter = st.selectbox("branch", branches, label_visibility="collapsed")
    df = inv.copy()
    if search:
        df = df[df["Medicine_Name"].str.contains(search, case=False)]
    if branch_filter != "All":
        df = df[df["Branch_ID"] == branch_filter]
    df["Stock Level"] = (df["Closing_Stock"] / df["Minimum_Stock_Level"] * 100).round(0).astype(int).astype(str) + "% of min"
    df["Status"] = df["Stockout_Risk"].apply(status_pill)
    df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"]).dt.strftime("%Y-%m-%d")
    display_df = df[["Medicine_Name", "Branch_ID", "Batch_ID", "Closing_Stock",
                      "Minimum_Stock_Level", "Stock Level", "Expiry_Date", "Unit_Price"]].rename(
        columns={"Medicine_Name": "Medicine", "Branch_ID": "Branch", "Closing_Stock": "Stock",
                 "Minimum_Stock_Level": "Min Stock", "Unit_Price": "Price/Unit"}
    )
    display_df["Status"] = df["Status"]
    st.write(display_df.to_html(escape=False, index=False), unsafe_allow_html=True)

# ================================================================
#  EXPIRY
# ================================================================
elif page == "Expiry":
    page_header("Expiry", "Hospital Inventory System", critical_count, expiry_alerts)

    c1, c2, c3 = st.columns(3)
    for c, status, icon in zip([c1, c2, c3], ["EXPIRED", "NEAR EXPIRY", "GOOD"], ["🗑️", "🟠", "🟢"]):
        with c:
            st.metric(f"{icon} {status}", (expiry_df["Calculated_Expiry_Status"] == status).sum())

    panel_start("FEFO PRIORITY ORDER", "Issue earliest-expiry batches first")

    fefo = expiry_df.sort_values("FEFO_Priority").reset_index(drop=True)
    fefo.insert(0, "Priority", ["#" + str(i + 1) for i in range(len(fefo))])
    fefo["Status Badge"] = fefo["Calculated_Expiry_Status"].apply(status_pill)
    fefo["Days Left Display"] = fefo["Days_To_Expiry"].apply(lambda d: "EXPIRED" if d < 0 else f"{d}d")
    fefo["Action"] = (
        "<button style='background:none;border:1px solid #1e2634;color:#e6e9ef;"
        "border-radius:5px;padding:3px 10px;'>Dispose</button>"
    )

    view = fefo[["Priority", "Medicine_Name", "Branch_ID", "Batch_ID",
                 "Closing_Stock", "Days Left Display"]].rename(
        columns={"Medicine_Name": "Medicine", "Branch_ID": "Branch",
                 "Closing_Stock": "Stock", "Days Left Display": "Days Left"}
    )
    view["Status"] = fefo["Status Badge"]
    view["Action"] = fefo["Action"]

    st.write(view.to_html(escape=False, index=False), unsafe_allow_html=True)
    panel_end()

# ================================================================
#  AI PREDICTION
# ================================================================
elif page == "AI Prediction":
    page_header("AI Prediction", "Hospital Inventory System", critical_count, expiry_alerts)
    panel_start("AI Demand Prediction", "Random Forest Regressor — time-based train/test split, lag features")

    all_meds = sorted(stockout_df["Medicine_Name"].unique())
    all_branches = sorted(stockout_df["Branch_ID"].unique())
    med = st.radio("med", all_meds, horizontal=True, label_visibility="collapsed")
    branch = st.radio("branch", all_branches, horizontal=True, label_visibility="collapsed")
    panel_end()

    predictions_df, mae, rmse = train_and_predict()
    row = predictions_df[
        (predictions_df["Medicine_Name"] == med) & (predictions_df["Branch_ID"] == branch)
    ]
    predicted_daily = row["Predicted_Daily_Demand"].values[0] if not row.empty else None

    left, right = st.columns([2.2, 1])
    with left:
        panel_start(f"{med} — {branch} — Historical Demand", "")
        hist = get_monthly_usage(medicine_name=med, branch_id=branch)
        if hist.empty:
            st.warning("No usage history for this medicine/branch combination.")
        else:
            fig = go.Figure(go.Scatter(x=hist["Month"], y=hist["Used_Quantity"], mode="lines+markers",
                                        line=dict(color=TEAL, width=2), name="Historical"))
            fig.update_layout(height=340, plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
                               margin=dict(l=10, r=10, t=10, b=10),
                               xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

        if predicted_daily is not None:
            approx_month = predicted_daily * 30
            st.markdown(f"""
            <div style="border:1px dashed {BORDER};border-radius:8px;padding:14px;display:flex;justify-content:space-between;">
                <span style="color:{TEXT_MUTED}">Predicted next month (≈30 days)</span>
                <span style="color:{ORANGE};font-weight:700;font-family:monospace;">{approx_month:,.0f} units</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Not enough history yet to generate a prediction for this combination.")
        panel_end()

    with right:
        panel_start("MODEL PERFORMANCE", "")
        for label, val in [("Model", "Random Forest"), ("MAE", f"{mae} units"),
                            ("RMSE", f"{rmse} units"), ("Train Split", "80 / 20"),
                            ("Features", "lag-1, lag-2, lag-3")]:
            st.markdown(f"""<div style="display:flex;justify-content:space-between;padding:6px 0;
                        border-bottom:1px solid {BORDER};font-size:0.88rem;">
                        <span style="color:{TEXT_MUTED}">{label}</span><span>{val}</span></div>""",
                        unsafe_allow_html=True)
        panel_end()

        panel_start("STOCK-OUT RISK", "")
        risky = stockout_df[stockout_df["Stockout_Risk"] == "HIGH RISK"].head(6)
        if risky.empty:
            st.success("No high-risk items right now.")
        for r in risky.itertuples():
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;
                        border-bottom:1px solid {BORDER};">
                <div><b>{r.Medicine_Name}</b><div style="color:{TEXT_MUTED};font-size:0.78rem;">
                    {r.Branch_ID}</div></div>
                {status_pill(r.Stockout_Risk)}
            </div>""", unsafe_allow_html=True)
        panel_end()

# ================================================================
#  TRANSFER
# ================================================================
elif page == "Transfer":
    page_header("Transfer", "Hospital Inventory System", critical_count, expiry_alerts)
    st.markdown("### Transfer Recommendations")
    st.caption("AI-driven transfer scoring — excess detection, shortage matching, expiry urgency")
    st.markdown("<br>", unsafe_allow_html=True)

    recs = generate_transfer_recommendations()

    if recs.empty:
        st.success("No transfer recommendations right now — all branches are balanced.")
    else:
        cols = st.columns(3)
        for i, r in recs.iterrows():
            from_b = r.get("From_Branch", r.get("Source_Branch_ID", ""))
            to_b = r.get("To_Branch", r.get("Destination_Branch_ID", ""))
            qty = r.get("Transfer_Quantity", r.get("Recommended_Transfer_Qty", ""))
            reason = r.get("Reason", "")
            med = r.get("Medicine_Name", "")

            card_html = (
                f'<div class="pt-card" style="--accent:{TEAL}; margin-bottom:12px;">'
                f'<div style="font-size:1.05rem; font-weight:700;">{med}</div>'
                f'<br>'
                f'<div style="display:flex; gap:10px; align-items:center;">'
                f'<div style="flex:1; border:1px solid {BORDER}; border-radius:8px; padding:10px;">'
                f'<div style="color:{TEXT_MUTED}; font-size:0.7rem;">FROM</div>'
                f'<div style="font-weight:700;">{from_b}</div>'
                f'</div>'
                f'<div style="color:{TEAL}; font-size:1.2rem;">&rarr;</div>'
                f'<div style="flex:1; border:1px solid {BORDER}; border-radius:8px; padding:10px;">'
                f'<div style="color:{TEXT_MUTED}; font-size:0.7rem;">TO</div>'
                f'<div style="font-weight:700;">{to_b}</div>'
                f'</div>'
                f'</div>'
                f'<br>'
                f'<div style="color:{TEXT_MUTED}; font-size:0.7rem;">QUANTITY</div>'
                f'<div style="font-weight:700;">{qty} units</div>'
                f'<br>'
                f'<div style="color:{TEXT_MUTED}; font-size:0.7rem; letter-spacing:.05em;">REASON</div>'
                f'<div style="font-size:0.82rem; margin-top:4px;">&#9656; {reason}</div>'
                f'</div>'
            )

            with cols[i % 3]:
                st.markdown(card_html, unsafe_allow_html=True)

                if st.button("Approve Transfer", key=f"approve_{i}", width="stretch"):
                    conn = sqlite3.connect(os.path.join(
                        os.path.dirname(os.path.abspath(__file__)), "pharma_trace.db"
                    ))
                    cur = conn.cursor()
                    cur.execute("""
                        INSERT INTO transfers_log (Medicine_Name, From_Branch, To_Branch, Transfer_Quantity, Timestamp, Status)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (med, from_b, to_b, qty, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "APPROVED"))
                    conn.commit()
                    conn.close()
                    st.success(f"Approved: {qty} units of {med} from {from_b} to {to_b}")

# ================================================================
#  REPORTS
# ================================================================
elif page == "Reports":
    page_header("Reports", "Hospital Inventory System", critical_count, expiry_alerts)

    total_high_risk = (stockout_df["Stockout_Risk"] == "HIGH RISK").sum()
    transfers_available = len(generate_transfer_recommendations())

    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("EXPIRED BATCH COUNT", int((expiry_df["Calculated_Expiry_Status"] == "EXPIRED").sum()), "", RED)
    with c2: kpi_card("TRANSFER RECS AVAILABLE", transfers_available, "", GREEN)
    with c3: kpi_card("STOCK-OUT EVENTS (HIGH RISK)", total_high_risk, "", ORANGE)
    with c4: kpi_card("MEDICINES MONITORED", stockout_df["Medicine_Name"].nunique(), "", BLUE)

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        panel_start("Consumption by Branch (latest month)")
        bc = get_branch_monthly_consumption()
        fig = go.Figure(go.Bar(x=bc["Branch_ID"], y=bc["Used_Quantity"],
                                marker_color=[TEAL, BLUE, PURPLE, ORANGE][:len(bc)],
                                text=bc["Used_Quantity"].round(0), textposition="outside"))
        fig.update_layout(height=280, plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
                           margin=dict(l=10, r=10, t=10, b=10),
                           xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, showticklabels=False))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        panel_end()

    with right:
        panel_start("Top Medicines by Consumption")
        top = get_top_medicines_by_consumption(5)
        colors = [TEAL, BLUE, RED, ORANGE, PURPLE]
        fig = go.Figure(go.Bar(x=top["Medicine_Name"], y=top["Used_Quantity"],
                                marker_color=colors[:len(top)], text=top["Used_Quantity"].round(0), textposition="outside"))
        fig.update_layout(height=280, plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
                           margin=dict(l=10, r=10, t=10, b=10),
                           xaxis=dict(gridcolor=BORDER), yaxis=dict(gridcolor=BORDER, showticklabels=False))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        panel_end()

    panel_start("Branch Performance Summary")
    perf = stockout_df.groupby("Branch_ID").agg(
        Total_Stock=("Closing_Stock", "sum"),
        High_Risk_Items=("Stockout_Risk", lambda x: (x == "HIGH RISK").sum())
    ).reset_index()
    exp_by_branch = expiry_df.groupby("Branch_ID").agg(
        Near_Expiry=("Calculated_Expiry_Status", lambda x: x.isin(["NEAR EXPIRY", "EXPIRED"]).sum())
    ).reset_index()
    perf = perf.merge(exp_by_branch, on="Branch_ID", how="left").fillna(0)

    def rate_performance(row):
        if row["High_Risk_Items"] == 0 and row["Near_Expiry"] <= 1:
            return "EXCELLENT"
        elif row["High_Risk_Items"] <= 1:
            return "GOOD"
        else:
            return "NEEDS ATTENTION"
    perf["Performance"] = perf.apply(rate_performance, axis=1)
    perf["Performance Badge"] = perf["Performance"].apply(status_pill)
    perf_display = perf.rename(columns={"Branch_ID": "Branch"})
    perf_display["Performance"] = perf["Performance Badge"]
    st.write(perf_display[["Branch", "Total_Stock", "High_Risk_Items", "Near_Expiry", "Performance"]]
             .to_html(escape=False, index=False), unsafe_allow_html=True)
    panel_end()