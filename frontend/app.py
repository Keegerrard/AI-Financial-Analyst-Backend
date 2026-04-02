"""FinancePilot — Professional AI Financial Research Terminal"""
import html
import streamlit as st
import requests
from datetime import datetime

from components.sidebar import render_sidebar
from components.market_overview import render_market_overview
from components.news_feed import render_news_feed
from components.chat_interface import render_chat_messages, handle_chat_input
from components.fundamentals import render_fundamentals
from components.charts import (
    create_candlestick_chart, create_line_chart, create_volume_chart,
    create_dividend_chart, create_comparison_chart, create_performance_comparison,
    create_volume_comparison, create_metrics_comparison, create_scatter_plot,
    create_correlation_heatmap,
)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FinancePilot — AI Research Terminal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "http://localhost:8000"

# ── Professional dark terminal CSS ────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global reset / base ──────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    color: #e2e8f0;
}
.stApp {
    background-color: #0a0e1a;
}
/* ── Sidebar ──────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background-color: #0d1117 !important;
    border-right: 1px solid #1e2d3d;
}
section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}
/* ── Text inputs ──────────────────────────────────────────────────── */
input[type="text"], textarea {
    background-color: #111827 !important;
    border: 1px solid #1e2d3d !important;
    color: #e2e8f0 !important;
    border-radius: 6px !important;
}
/* ── Buttons ──────────────────────────────────────────────────────── */
.stButton > button {
    background-color: #111827;
    border: 1px solid #1e2d3d;
    color: #94a3b8;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 500;
    transition: all 0.15s;
}
.stButton > button:hover {
    border-color: #00d4ff;
    color: #00d4ff;
    background-color: rgba(0, 212, 255, 0.06);
}
.stButton > button[kind="primary"] {
    background-color: rgba(0, 212, 255, 0.1);
    border-color: #00d4ff;
    color: #00d4ff;
    font-weight: 700;
}
.stButton > button[kind="primary"]:hover {
    background-color: rgba(0, 212, 255, 0.2);
}
/* ── Tabs ─────────────────────────────────────────────────────────── */
.stTabs [role="tablist"] {
    background: #0d1117;
    border-bottom: 1px solid #1e2d3d;
    gap: 0;
}
.stTabs [role="tab"] {
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.04em;
    padding: 10px 20px;
    border-bottom: 2px solid transparent;
}
.stTabs [role="tab"][aria-selected="true"] {
    color: #00d4ff;
    border-bottom: 2px solid #00d4ff;
    background: rgba(0, 212, 255, 0.04);
}
/* ── Metrics ──────────────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #1e2d3d;
    border-radius: 8px;
    padding: 10px 14px;
}
[data-testid="stMetricLabel"] {
    color: #64748b !important;
    font-size: 10px !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
[data-testid="stMetricValue"] {
    color: #e2e8f0 !important;
    font-family: 'Courier New', monospace !important;
    font-size: 17px !important;
}
[data-testid="stMetricDelta"] svg { display: none; }
[data-testid="stMetricDelta"] > div { font-size: 12px !important; }
/* ── Expanders ────────────────────────────────────────────────────── */
details {
    background: #111827;
    border: 1px solid #1e2d3d;
    border-radius: 8px;
    margin: 6px 0;
}
summary {
    padding: 10px 16px;
    font-size: 13px;
    color: #94a3b8;
    font-weight: 600;
    cursor: pointer;
}
/* ── Spinner ──────────────────────────────────────────────────────── */
.stSpinner > div { border-top-color: #00d4ff !important; }
/* ── Scrollbar ────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: #1e2d3d; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #2d3e50; }
/* ── Chat messages ────────────────────────────────────────────────── */
[data-testid="chat-message-container"] {
    background: #111827;
    border: 1px solid #1e2d3d;
    border-radius: 8px;
}
/* ── Plotly charts background ─────────────────────────────────────── */
.js-plotly-plot .plotly .bg { fill: #0a0e1a !important; }
/* ── Select/slider ────────────────────────────────────────────────── */
.stSelectbox > div > div,
.stSlider > div { color: #e2e8f0 !important; }
/* ── Info / success / error boxes ────────────────────────────────── */
.stAlert { border-radius: 6px !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────────────────────
for k, v in {
    "messages": [],
    "quick_question": None,
    "ticker": "AAPL",
    "period": "3mo",
    "news_loaded": False,
    "watchlist": ["AAPL", "MSFT", "NVDA", "GOOGL", "TSLA", "AMZN", "META"],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar (returns current selections) ─────────────────────────────────────
ticker, period = render_sidebar(API_URL)
st.session_state.ticker = ticker
st.session_state.period = period

# ── Top Header Bar ────────────────────────────────────────────────────────────
header_col, clock_col = st.columns([5, 1])
with header_col:
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:16px;padding:6px 0 2px;">
        <span style="font-size:24px;font-weight:900;color:#00d4ff;letter-spacing:0.04em;">
        📈 FinancePilot
        </span>
        <span style="font-size:13px;color:#64748b;border-left:1px solid #1e2d3d;padding-left:16px;">
        AI Research Terminal · Gemini 2.0 Flash
        </span>
        </div>""",
        unsafe_allow_html=True,
    )
with clock_col:
    now = datetime.now().strftime("%a %b %d · %H:%M")
    st.markdown(
        f"<div style='text-align:right;color:#64748b;font-size:12px;padding-top:12px;font-family:monospace;'>{now} EST</div>",
        unsafe_allow_html=True,
    )

st.markdown("<hr style='border:1px solid #1e2d3d;margin:4px 0 10px;'>", unsafe_allow_html=True)

# ── Quick price ticker bar ────────────────────────────────────────────────────
if ticker:
    try:
        q = requests.get(f"{API_URL}/quick-price/{ticker}", timeout=5)
        if q.status_code == 200:
            d = q.json()
            price = d.get("price", 0)
            chg = d.get("change", 0)
            chg_pct = d.get("change_pct", 0)
            chg_color = "#00d084" if chg_pct >= 0 else "#ff4d4d"
            chg_sign = "+" if chg_pct >= 0 else ""
            fund_quick = None
            try:
                fq = requests.get(f"{API_URL}/fundamentals/{ticker}", timeout=8)
                if fq.status_code == 200:
                    fund_quick = fq.json()
            except Exception:
                pass

            cols = st.columns([2, 1, 1, 1, 1, 1, 1])
            with cols[0]:
                st.markdown(
                    f"""<div style="padding:6px 0;">
                    <span style="font-size:22px;font-weight:800;color:#e2e8f0;font-family:'Courier New',monospace;">${price:.2f}</span>
                    &nbsp;<span style="font-size:14px;color:{chg_color};">{chg_sign}{chg:.2f} ({chg_sign}{chg_pct:.2f}%)</span>
                    &nbsp;<span style="font-size:12px;color:#64748b;">{ticker}</span>
                    </div>""",
                    unsafe_allow_html=True,
                )

            if fund_quick:
                p_data = fund_quick.get("price", {})
                val_data = fund_quick.get("valuation", {})

                def _sb(label, val, prefix="", suffix="", decimals=2):
                    v = val if val is not None else "—"
                    try:
                        vstr = f"{prefix}{float(val):.{decimals}f}{suffix}"
                    except Exception:
                        vstr = "—"
                    st.metric(label, vstr)

                with cols[1]:
                    mc = p_data.get("market_cap", 0)
                    mc_str = f"${mc/1e12:.2f}T" if mc >= 1e12 else f"${mc/1e9:.1f}B" if mc else "—"
                    st.metric("Mkt Cap", mc_str)
                with cols[2]:
                    pe = val_data.get("pe_ratio")
                    st.metric("P/E", f"{pe:.1f}x" if pe else "—")
                with cols[3]:
                    ev = val_data.get("ev_ebitda")
                    st.metric("EV/EBITDA", f"{ev:.1f}x" if ev else "—")
                with cols[4]:
                    beta = p_data.get("beta")
                    st.metric("Beta", f"{beta:.2f}" if beta else "—")
                with cols[5]:
                    dy = p_data.get("dividend_yield", 0)
                    st.metric("Div Yield", f"{dy:.2f}%" if dy else "—")
                with cols[6]:
                    eps = p_data.get("eps")
                    st.metric("EPS", f"${eps:.2f}" if eps else "—")
    except Exception:
        pass

st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)

# ── Main tabs ─────────────────────────────────────────────────────────────────
tab_terminal, tab_analysis, tab_market, tab_chat = st.tabs([
    "📊  Terminal",
    "🔬  Deep Analysis",
    "🌍  Market",
    "💬  AI Chat",
])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — TERMINAL (chart + metrics + quick chat)
# ════════════════════════════════════════════════════════════════════════════
with tab_terminal:
    if not ticker:
        st.info("Enter a ticker in the sidebar to get started.")
    else:
        # Fetch stock data
        try:
            with st.spinner("Loading chart and data…"):
                resp = requests.post(
                    f"{API_URL}/query",
                    json={
                        "question": f"Show me the candlestick chart for {ticker}",
                        "ticker": ticker,
                        "period": period,
                    },
                    timeout=45,
                )
            if resp.status_code == 200:
                result = resp.json()
                data = result.get("data", {})
                answer = result.get("answer", "") or ""
                chart_type = result.get("chart_type", "none")
                answer_safe = html.escape(answer[:800])

                chart_col, info_col = st.columns([3, 1])

                with chart_col:
                    fig = None
                    # Always try candlestick first
                    if chart_type == "candlestick" and data:
                        fig = create_candlestick_chart(data, ticker)
                    elif chart_type == "line" and data:
                        fig = create_line_chart(data, ticker)
                    else:
                        # Fetch candlestick data directly
                        with st.spinner("Fetching price series…"):
                            cr = requests.post(
                                f"{API_URL}/query",
                                json={"question": "Show candlestick chart", "ticker": ticker, "period": period},
                                timeout=30,
                            )
                        if cr.status_code == 200:
                            cdata = cr.json().get("data", {})
                            fig = create_candlestick_chart(cdata, ticker) if cdata else None
                        else:
                            fig = None
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    elif not data:
                        st.warning(
                            "No price series returned. Check that the **backend** is running "
                            f"and `{API_URL}` is reachable (yfinance may be blocked or rate-limited)."
                        )

                with info_col:
                    # AI summary card
                    st.markdown(
                        f"""<div style="background:#111827;border:1px solid #1e2d3d;border-radius:10px;
                                        padding:14px;margin-bottom:12px;">
                        <div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;
                                    color:#64748b;margin-bottom:8px;">AI Snapshot</div>
                        <div style="font-size:12px;color:#cbd5e1;line-height:1.7;white-space:pre-wrap;">{answer_safe}</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )

                    # 52-week price bar
                    try:
                        fq = requests.get(f"{API_URL}/fundamentals/{ticker}", timeout=8)
                        if fq.status_code == 200:
                            fd = fq.json()
                            p = fd.get("price", {})
                            hi = p.get("week52_high")
                            lo = p.get("week52_low")
                            cur = p.get("current", 0)
                            if hi and lo and hi > lo:
                                pct_pos = (cur - lo) / (hi - lo) * 100
                                st.markdown(
                                    f"""<div style="background:#111827;border:1px solid #1e2d3d;
                                                    border-radius:10px;padding:14px;margin-bottom:12px;">
                                    <div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;
                                                color:#64748b;margin-bottom:10px;">52-Week Range</div>
                                    <div style="position:relative;height:6px;background:#1e2d3d;
                                                border-radius:3px;margin:8px 0;">
                                        <div style="position:absolute;left:{pct_pos:.1f}%;top:-3px;
                                                    width:12px;height:12px;background:#00d4ff;
                                                    border-radius:50%;transform:translateX(-50%);"></div>
                                    </div>
                                    <div style="display:flex;justify-content:space-between;
                                                font-size:11px;color:#64748b;margin-top:12px;">
                                        <span style="color:#ff4d4d;">${lo:.2f}</span>
                                        <span style="color:#e2e8f0;font-weight:700;">${cur:.2f}</span>
                                        <span style="color:#00d084;">${hi:.2f}</span>
                                    </div>
                                    </div>""",
                                    unsafe_allow_html=True,
                                )

                            # Quick fundamentals mini-table
                            val = fd.get("valuation", {})
                            prof = fd.get("profitability", {})
                            health = fd.get("financial_health", {})
                            rows = [
                                ("P/E (TTM)", f"{val.get('pe_ratio', 0):.1f}x" if val.get('pe_ratio') else "N/A"),
                                ("Fwd P/E", f"{val.get('forward_pe', 0):.1f}x" if val.get('forward_pe') else "N/A"),
                                ("ROE", f"{prof.get('roe', 0):.1f}%" if prof.get('roe') else "N/A"),
                                ("Net Margin", f"{prof.get('net_margin', 0):.1f}%" if prof.get('net_margin') else "N/A"),
                                ("D/E", f"{health.get('debt_equity', 0):.2f}" if health.get('debt_equity') else "N/A"),
                                ("FCF", f"${health.get('free_cashflow', 0)/1e9:.1f}B" if health.get('free_cashflow') else "N/A"),
                            ]
                            rows_html = "".join(
                                f"""<div style="display:flex;justify-content:space-between;
                                            padding:5px 0;border-bottom:1px solid #1e2d3d;">
                                    <span style="color:#64748b;font-size:11px;">{l}</span>
                                    <span style="color:#e2e8f0;font-size:11px;font-family:'Courier New',monospace;
                                                font-weight:600;">{v}</span>
                                </div>"""
                                for l, v in rows
                            )
                            st.markdown(
                                f"""<div style="background:#111827;border:1px solid #1e2d3d;
                                                border-radius:10px;padding:14px;">
                                <div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;
                                            color:#64748b;margin-bottom:8px;">Key Ratios</div>
                                {rows_html}
                                </div>""",
                                unsafe_allow_html=True,
                            )
                    except Exception:
                        pass

            else:
                st.error(f"API error: {resp.json().get('detail', 'Unknown')}")
        except Exception as e:
            st.error(f"Could not reach backend: {e}")
            st.info("Make sure the backend is running: `python backend/main.py`")

# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — DEEP ANALYSIS
# ════════════════════════════════════════════════════════════════════════════
with tab_analysis:
    render_fundamentals(API_URL, ticker)

# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — MARKET (overview + news)
# ════════════════════════════════════════════════════════════════════════════
with tab_market:
    st.markdown(
        "<div style='font-size:11px;text-transform:uppercase;letter-spacing:0.1em;color:#64748b;margin-bottom:12px;'>Market Pulse</div>",
        unsafe_allow_html=True,
    )

    if not st.session_state.get("news_loaded", False):
        st.info("Click the button below to load live market data and news.")
        if st.button("🔄 Load Market Data & News", type="primary", use_container_width=False):
            st.session_state.news_loaded = True
            st.rerun()
    else:
        render_market_overview(API_URL)
        st.markdown("<hr style='border:1px solid #1e2d3d;margin:18px 0;'>", unsafe_allow_html=True)
        render_news_feed(API_URL)

# ════════════════════════════════════════════════════════════════════════════
# TAB 4 — AI CHAT
# ════════════════════════════════════════════════════════════════════════════
with tab_chat:
    st.markdown(
        "<div style='font-size:11px;text-transform:uppercase;letter-spacing:0.1em;color:#64748b;margin-bottom:8px;'>Natural Language Research Assistant</div>",
        unsafe_allow_html=True,
    )
    render_chat_messages()

# ── Handle quick-questions from sidebar buttons ───────────────────────────────
if st.session_state.quick_question:
    prompt = st.session_state.quick_question
    st.session_state.quick_question = None
    handle_chat_input(prompt, ticker, period, API_URL)
    st.rerun()

# ── Chat input (global — visible on Chat tab) ─────────────────────────────────
prompt = st.chat_input(f"Ask me anything about {ticker or 'any stock'} …")
if prompt:
    handle_chat_input(prompt, ticker, period, API_URL)
