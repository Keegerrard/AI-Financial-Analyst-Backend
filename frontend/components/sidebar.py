"""Sidebar — ticker input, time period, and watchlist with live prices."""
import streamlit as st
import requests


DEFAULT_WATCHLIST = ["AAPL", "MSFT", "NVDA", "GOOGL", "TSLA", "AMZN", "META"]


def _price_row(ticker, data):
    price = data.get("price", 0)
    chg = data.get("change", 0)
    chg_pct = data.get("change_pct", 0)
    color = "#00d084" if chg_pct >= 0 else "#ff4d4d"
    sign = "+" if chg_pct >= 0 else ""
    error = data.get("error")
    if error:
        right = f"<span style='color:#64748b;font-size:11px;'>—</span>"
    else:
        right = (
            f"<span style='font-family:\"Courier New\",monospace;font-size:13px;"
            f"font-weight:600;color:#e2e8f0;'>${price:.2f}</span>"
            f"<br><span style='font-size:10px;color:{color};'>"
            f"{sign}{chg_pct:.2f}%</span>"
        )
    return f"""
    <div style="display:flex;justify-content:space-between;align-items:center;
                padding:8px 10px;margin:3px 0;background:#111827;
                border-radius:6px;border:1px solid #1e2d3d;cursor:pointer;">
        <span style="font-size:12px;font-weight:700;color:#00d4ff;">{ticker}</span>
        <div style="text-align:right;">{right}</div>
    </div>"""


def render_sidebar(api_url="http://localhost:8000"):
    with st.sidebar:
        # ── Logo / brand ──────────────────────────────────────────────────
        st.markdown(
            """<div style="text-align:center;padding:4px 0 12px;">
            <span style="font-size:22px;font-weight:900;color:#00d4ff;letter-spacing:0.05em;">
            FinancePilot
            </span>
            <div style="font-size:10px;color:#64748b;letter-spacing:0.15em;margin-top:2px;">
            AI · RESEARCH · TERMINAL
            </div></div>""",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='border:1px solid #1e2d3d;margin:0 0 12px;'>", unsafe_allow_html=True)

        # ── Ticker input ──────────────────────────────────────────────────
        ticker = st.text_input(
            "Ticker Symbol",
            value=st.session_state.get("ticker", "AAPL"),
            placeholder="AAPL, MSFT, TSLA…",
            help="Enter any US or international ticker",
        ).upper().strip()

        period = st.select_slider(
            "Time Period",
            options=["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"],
            value=st.session_state.get("period", "3mo"),
        )

        st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)

        # Quick-fire presets
        st.markdown(
            "<div style='font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px;'>Quick Actions</div>",
            unsafe_allow_html=True,
        )
        qa_cols = st.columns(2)
        with qa_cols[0]:
            if st.button("📊 Chart", use_container_width=True):
                st.session_state.quick_question = f"Show me the candlestick chart for {ticker}"
            if st.button("📈 Performance", use_container_width=True):
                st.session_state.quick_question = f"How has {ticker} performed?"
        with qa_cols[1]:
            if st.button("🏢 Company", use_container_width=True):
                st.session_state.quick_question = f"Tell me about {ticker}"
            if st.button("💰 Dividends", use_container_width=True):
                st.session_state.quick_question = f"Show {ticker} dividend history"

        st.markdown("<hr style='border:1px solid #1e2d3d;margin:10px 0;'>", unsafe_allow_html=True)

        # ── Comparison shortcuts ──────────────────────────────────────────
        st.markdown(
            "<div style='font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px;'>Compare</div>",
            unsafe_allow_html=True,
        )
        cmp_cols = st.columns(2)
        pairs = [("AAPL vs MSFT", "Compare AAPL vs MSFT"), ("TSLA vs NVDA", "Compare TSLA vs NVDA"),
                 ("GOOGL vs META", "Compare GOOGL vs META"), ("SPY vs QQQ", "Compare SPY vs QQQ")]
        for i, (label, q) in enumerate(pairs):
            col = cmp_cols[i % 2]
            if col.button(label, use_container_width=True, key=f"cmp_{i}"):
                st.session_state.quick_question = q

        st.markdown("<hr style='border:1px solid #1e2d3d;margin:10px 0;'>", unsafe_allow_html=True)

        # ── Live Watchlist ────────────────────────────────────────────────
        st.markdown(
            "<div style='font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>Watchlist</div>",
            unsafe_allow_html=True,
        )

        # Allow adding tickers to watchlist
        if "watchlist" not in st.session_state:
            st.session_state.watchlist = DEFAULT_WATCHLIST.copy()

        add_col, btn_col = st.columns([3, 1])
        with add_col:
            new_ticker = st.text_input("Add ticker", key="wl_add", label_visibility="collapsed", placeholder="e.g. AMZN")
        with btn_col:
            if st.button("＋", use_container_width=True, key="wl_add_btn"):
                t = new_ticker.upper().strip()
                if t and t not in st.session_state.watchlist:
                    st.session_state.watchlist.append(t)
                    st.rerun()

        # Fetch live prices for watchlist
        wl_prices = {}
        for wl_ticker in st.session_state.watchlist:
            try:
                r = requests.get(f"{api_url}/quick-price/{wl_ticker}", timeout=5)
                if r.status_code == 200:
                    wl_prices[wl_ticker] = r.json()
                else:
                    wl_prices[wl_ticker] = {"error": "fetch failed"}
            except Exception:
                wl_prices[wl_ticker] = {"error": "no connection"}

        for wl_ticker in st.session_state.watchlist:
            data = wl_prices.get(wl_ticker, {})
            row_html = _price_row(wl_ticker, data)
            st.markdown(row_html, unsafe_allow_html=True)
            if st.button(f"Load {wl_ticker}", key=f"wl_load_{wl_ticker}", help=f"Analyse {wl_ticker}"):
                st.session_state.ticker = wl_ticker
                ticker = wl_ticker
                st.rerun()

        st.markdown("<hr style='border:1px solid #1e2d3d;margin:10px 0;'>", unsafe_allow_html=True)

        # ── Clear chat ────────────────────────────────────────────────────
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        st.markdown(
            "<div style='font-size:10px;color:#1e2d3d;text-align:center;margin-top:8px;'>Powered by Gemini 2.0 Flash · yfinance</div>",
            unsafe_allow_html=True,
        )

    return ticker, period
