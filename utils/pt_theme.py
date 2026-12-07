import streamlit as st

# ---- Color tokens ----
BG_MAIN      = "#0a0e17"
BG_PANEL     = "#0f1420"
BG_CARD      = "#111826"
BORDER       = "#1e2634"
TEXT_PRIMARY = "#e6e9ef"
TEXT_MUTED   = "#7c8698"

TEAL    = "#14c8a0"
RED     = "#ef4444"
ORANGE  = "#f59e0b"
BLUE    = "#3b82f6"
PURPLE  = "#a855f7"
GREEN   = "#22c55e"
GRAY    = "#64748b"

STATUS_COLORS = {
    "SAFE":        (GREEN,  "rgba(34,197,94,0.12)"),
    "GOOD":        (GREEN,  "rgba(34,197,94,0.12)"),
    "MONITOR":     (ORANGE, "rgba(245,158,11,0.12)"),
    "CRITICAL":    (RED,    "rgba(239,68,68,0.12)"),
    "NEAR EXPIRY": (ORANGE, "rgba(245,158,11,0.12)"),
    "EXPIRED":     (GRAY,   "rgba(100,116,139,0.12)"),
    "HIGH":        (ORANGE, "rgba(245,158,11,0.12)"),
    "LOW":         (GREEN,  "rgba(34,197,94,0.12)"),
    "HIGH RISK":   (RED,    "rgba(239,68,68,0.12)"),
    "MEDIUM RISK": (ORANGE, "rgba(245,158,11,0.12)"),
    "LOW RISK":    (GREEN,  "rgba(34,197,94,0.12)"),
    "EXCELLENT":   (GREEN,  "rgba(34,197,94,0.12)"),
}


def inject_css():
    st.markdown(f"""
    <style>
        #MainMenu, footer {{visibility: hidden;}}
        .stApp {{
            background-color: {BG_MAIN};
            color: {TEXT_PRIMARY};
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {BG_PANEL};
            border-right: 1px solid {BORDER};
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top: 1.5rem;
        }}
        
        /* ---- Sidebar nav radio styled as clickable list ---- */
        section[data-testid="stSidebar"] div[role="radiogroup"] {{
            gap: 4px;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label {{
            background: transparent;
            border-radius: 8px;
            padding: 10px 14px;
            width: 100%;
            display: flex;
            align-items: center;
            transition: background 0.15s ease, color 0.15s ease;
            cursor: pointer;
            border: 1px solid transparent;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
            background: rgba(20,200,160,0.08);
            border-color: {BORDER};
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
            background: rgba(20,200,160,0.14);
            border-color: {TEAL};
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{
            color: {TEAL} !important;
            font-weight: 700;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] input {{
            display: none;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label p {{
            font-size: 0.92rem;
            margin: 0;
        }}

        div.block-container {{
            padding-top: 5rem;
            max-width: 1500px;
        }}
        .pt-header-title {{
            font-size: 1.6rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin-bottom: 0;
        }}
        .pt-header-sub {{
            color: {TEXT_MUTED};
            font-family: monospace;
            font-size: 0.85rem;
        }}
        .pt-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-top: 3px solid var(--accent, {TEAL});
            border-radius: 10px;
            padding: 18px 20px;
            height: 100%;
        }}
        .pt-card-label {{
            color: {TEXT_MUTED};
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .pt-card-value {{
            font-size: 2.1rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 6px 0 2px 0;
        }}
        .pt-card-desc {{
            color: {TEXT_MUTED};
            font-size: 0.8rem;
        }}
        .pt-panel {{
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-left: 3px solid {TEAL};
            border-radius: 10px;
            padding: 20px 22px;
            margin-bottom: 18px;
        }}
        .pt-panel-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
        }}
        .pt-panel-sub {{
            color: {TEXT_MUTED};
            font-size: 0.82rem;
            margin-bottom: 14px;
        }}
        .pt-alert {{
            display: flex;
            gap: 12px;
            align-items: flex-start;
            padding: 12px 14px;
            border-radius: 8px;
            margin-bottom: 8px;
            font-size: 0.88rem;
            border: 1px solid {BORDER};
        }}
        .pt-alert-critical {{ background: rgba(239,68,68,0.08); border-color: rgba(239,68,68,0.3); }}
        .pt-alert-warning  {{ background: rgba(245,158,11,0.08); border-color: rgba(245,158,11,0.3); }}
        .pt-alert-info     {{ background: rgba(59,130,246,0.08); border-color: rgba(59,130,246,0.3); }}
        .pt-alert-success  {{ background: rgba(34,197,94,0.08); border-color: rgba(34,197,94,0.3); }}
        .pt-pill {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 5px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }}
        .pt-topbadge {{
            display: inline-block;
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 700;
            border: 1px solid;
            margin-left: 10px;
        }}
        div[data-baseweb="input"] > div {{
            background-color: {BG_CARD} !important;
            border-color: {BORDER} !important;
        }}
        .stButton > button {{
            background-color: {BG_CARD};
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER};
            border-radius: 6px;
        }}
        .stButton > button:hover {{
            border-color: {TEAL};
            color: {TEAL};
        }}
        thead tr th {{
            background-color: {BG_PANEL} !important;
            color: {TEXT_MUTED} !important;
        }}
        tbody tr td {{
            background-color: {BG_CARD} !important;
            color: {TEXT_PRIMARY} !important;
        }}
    </style>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str, critical: int, expiry_alerts: int):
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown(f'<div class="pt-header-title">{title}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="pt-header-sub">{subtitle}</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style="text-align:right;">
            <span class="pt-topbadge" style="color:{RED}; border-color:{RED};">● {critical} CRITICAL</span>
            <span class="pt-topbadge" style="color:{ORANGE}; border-color:{ORANGE};">{expiry_alerts} EXPIRY ALERTS</span>
        </div>
        """, unsafe_allow_html=True)
    st.markdown(f'<hr style="border-color:{BORDER}; margin-top:10px;">', unsafe_allow_html=True)


def kpi_card(label, value, desc, accent=TEAL, spark_fig_html=None):
    st.markdown(f"""
    <div class="pt-card" style="--accent:{accent};">
        <div class="pt-card-label">{label}</div>
        <div class="pt-card-value">{value}</div>
        <div class="pt-card-desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)


def status_pill(status: str):
    color, bg = STATUS_COLORS.get(status.upper(), (GRAY, "rgba(100,116,139,0.12)"))
    return f'<span class="pt-pill" style="color:{color}; background:{bg}; border:1px solid {color}55;">{status}</span>'


def alert_row(icon, text, kind="warning"):
    st.markdown(f"""
    <div class="pt-alert pt-alert-{kind}">
        <div>{icon}</div>
        <div>{text}</div>
    </div>
    """, unsafe_allow_html=True)


def panel_start(title, subtitle=""):
    st.markdown(f"""
    <div class="pt-panel">
        <div class="pt-panel-title">{title}</div>
        <div class="pt-panel-sub">{subtitle}</div>
    """, unsafe_allow_html=True)


def panel_end():
    st.markdown("</div>", unsafe_allow_html=True)


apply_custom_theme = inject_css