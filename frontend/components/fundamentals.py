"""Deep Fundamental Analysis + AI Investment Thesis component."""
import streamlit as st
import requests
from .charts import create_analyst_target_chart


# ── Formatting helpers ────────────────────────────────────────────────────────

def _fmt(val, prefix="", suffix="", decimals=2, na="N/A"):
    if val is None:
        return na
    try:
        return f"{prefix}{float(val):.{decimals}f}{suffix}"
    except Exception:
        return na


def _fmt_b(val, na="N/A"):
    if val is None:
        return na
    try:
        v = float(val)
        if abs(v) >= 1e12:
            return f"${v/1e12:.2f}T"
        elif abs(v) >= 1e9:
            return f"${v/1e9:.2f}B"
        elif abs(v) >= 1e6:
            return f"${v/1e6:.1f}M"
        return f"${v:,.0f}"
    except Exception:
        return na


def _color_val(val, good_high=True):
    """Return CSS color based on value sign/direction."""
    if val is None:
        return "#94a3b8"
    try:
        v = float(val)
        if good_high:
            return "#00d084" if v > 0 else "#ff4d4d"
        else:
            return "#ff4d4d" if v > 0 else "#00d084"
    except Exception:
        return "#94a3b8"


def _metric_card(label, value, sub=None, color=None):
    color = color or "#e2e8f0"
    sub_html = f"<div style='font-size:10px;color:#64748b;margin-top:2px;'>{sub}</div>" if sub else ""
    return f"""
    <div style="background:#111827;border:1px solid #1e2d3d;border-radius:8px;
                padding:12px 14px;text-align:center;">
        <div style="font-size:10px;color:#64748b;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:4px;">{label}</div>
        <div style="font-size:17px;font-weight:700;color:{color};
                    font-family:'Courier New',monospace;">{value}</div>
        {sub_html}
    </div>"""


def _rating_badge(rating):
    colors = {"BUY": ("#00d084", "#003d20"), "SELL": ("#ff4d4d", "#3d0000"), "HOLD": ("#fbbf24", "#3d2d00")}
    fg, bg = colors.get(rating, ("#e2e8f0", "#1e2d3d"))
    return (
        f"<span style='background:{bg};color:{fg};border:1.5px solid {fg};"
        f"padding:4px 16px;border-radius:4px;font-size:14px;"
        f"font-weight:800;letter-spacing:0.1em;'>{rating}</span>"
    )


def _conviction_badge(conviction):
    colors = {"High": "#00d084", "Medium": "#fbbf24", "Low": "#ff4d4d"}
    col = colors.get(conviction, "#94a3b8")
    return (
        f"<span style='color:{col};font-size:12px;font-weight:600;"
        f"text-transform:uppercase;letter-spacing:0.08em;'>{conviction} conviction</span>"
    )


def _moat_badge(moat):
    icons = {"Wide": "🏰", "Narrow": "🔒", "None": "⚠️"}
    colors = {"Wide": "#00d084", "Narrow": "#fbbf24", "None": "#ff4d4d"}
    col = colors.get(moat, "#94a3b8")
    return f"<span style='color:{col};font-size:12px;'>{icons.get(moat,'')}&nbsp;{moat} Moat</span>"


def _quality_bar(score):
    pct = int(score * 10)
    filled = int(score)
    bar = "█" * filled + "░" * (10 - filled)
    color = "#00d084" if score >= 7 else "#fbbf24" if score >= 4 else "#ff4d4d"
    return (
        f"<span style='color:{color};font-family:monospace;font-size:14px;'>{bar}</span>"
        f"&nbsp;<span style='color:{color};font-weight:700;'>{score}/10</span>"
    )


# ── Main render function ──────────────────────────────────────────────────────

def render_fundamentals(api_url: str, ticker: str):
    """Render the full Deep Analysis panel for the given ticker."""

    if not ticker:
        st.info("Enter a ticker in the sidebar to run a deep analysis.")
        return

    ticker = ticker.upper().strip()

    # ── Run Analysis button ───────────────────────────────────────────────────
    run_key = f"thesis_data_{ticker}"
    fund_key = f"fund_data_{ticker}"

    col_btn, col_note = st.columns([2, 5])
    with col_btn:
        run = st.button(
            f"🔬 Run Deep Analysis — {ticker}",
            type="primary",
            use_container_width=True,
        )
    with col_note:
        st.markdown(
            "<small style='color:#64748b;'>Pulls live fundamentals + generates a sell-side investment thesis via Gemini AI. ~15-30 sec.</small>",
            unsafe_allow_html=True,
        )

    if run:
        with st.spinner(f"Fetching fundamentals and generating thesis for {ticker}…"):
            try:
                fund_resp = requests.get(f"{api_url}/fundamentals/{ticker}", timeout=30)
                if fund_resp.status_code == 200:
                    st.session_state[fund_key] = fund_resp.json()
                else:
                    st.error(f"Fundamentals error: {fund_resp.json().get('detail', 'Unknown')}")
                    return

                thesis_resp = requests.post(
                    f"{api_url}/investment-thesis",
                    json={"ticker": ticker},
                    timeout=90,
                )
                if thesis_resp.status_code == 200:
                    st.session_state[run_key] = thesis_resp.json()
                else:
                    st.error(f"Thesis error: {thesis_resp.json().get('detail', 'Unknown')}")
                    return
            except Exception as e:
                st.error(f"Connection error: {e}")
                return

    # ── Display cached results ────────────────────────────────────────────────
    thesis = st.session_state.get(run_key)
    fund = st.session_state.get(fund_key)

    if not thesis or not fund:
        st.markdown(
            """<div style='text-align:center;padding:60px 0;color:#64748b;'>
            <div style='font-size:48px;'>🔬</div>
            <div style='font-size:16px;margin-top:12px;'>Click <strong style='color:#e2e8f0;'>Run Deep Analysis</strong> above to generate the investment thesis.</div>
            </div>""",
            unsafe_allow_html=True,
        )
        return

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 1 — Hero header
    # ════════════════════════════════════════════════════════════════════════
    p = fund.get("price", {})
    analyst = fund.get("analyst", {})
    rating = thesis.get("rating", "HOLD")
    conviction = thesis.get("conviction", "Medium")
    target = thesis.get("target_price")
    upside = thesis.get("upside_pct")
    quality = thesis.get("quality_score", 5)
    moat = thesis.get("moat_rating", "Narrow")
    current_price = p.get("current", 0)
    change = p.get("change", 0)
    change_pct = p.get("change_pct", 0)
    chg_color = "#00d084" if change_pct >= 0 else "#ff4d4d"
    chg_sign = "+" if change_pct >= 0 else ""

    upside_color = "#00d084" if (upside or 0) > 0 else "#ff4d4d"
    upside_str = _fmt(upside, suffix="%", decimals=1) if upside else "N/A"

    st.markdown(f"""
    <div style="background:#111827;border:1px solid #1e2d3d;border-radius:12px;
                padding:22px 28px;margin-bottom:18px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;">
            <div>
                <div style="display:flex;align-items:center;gap:14px;margin-bottom:6px;">
                    {_rating_badge(rating)}
                    {_conviction_badge(conviction)}
                    {_moat_badge(moat)}
                </div>
                <div style="font-size:26px;font-weight:800;color:#e2e8f0;margin-top:6px;">
                    {fund.get('name', ticker)}
                    &nbsp;<span style="font-size:16px;color:#64748b;">({ticker})</span>
                </div>
                <div style="font-size:13px;color:#64748b;margin-top:4px;">
                    {fund.get('sector','N/A')} · {fund.get('industry','N/A')} · {fund.get('exchange','N/A')}
                </div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:32px;font-weight:800;color:#e2e8f0;
                            font-family:'Courier New',monospace;">${current_price:.2f}</div>
                <div style="font-size:14px;color:{chg_color};">
                    {chg_sign}{change:.2f} ({chg_sign}{change_pct:.2f}%)
                </div>
            </div>
        </div>
        <div style="display:flex;gap:32px;margin-top:16px;flex-wrap:wrap;">
            <div>
                <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.08em;">12M Target</div>
                <div style="font-size:18px;font-weight:700;color:#e2e8f0;font-family:'Courier New',monospace;">
                    {_fmt(target, prefix='$', decimals=2)}
                </div>
            </div>
            <div>
                <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.08em;">Upside / Downside</div>
                <div style="font-size:18px;font-weight:700;color:{upside_color};font-family:'Courier New',monospace;">
                    {upside_str}
                </div>
            </div>
            <div>
                <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.08em;">Quality Score</div>
                <div style="font-size:14px;margin-top:4px;">{_quality_bar(quality)}</div>
            </div>
            <div>
                <div style="font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.08em;">Wall St. Consensus</div>
                <div style="font-size:14px;font-weight:600;color:#e2e8f0;margin-top:4px;">
                    {analyst.get('recommendation','N/A').upper()}
                    &nbsp;<span style="color:#64748b;font-size:12px;">({analyst.get('num_analysts',0)} analysts)</span>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Summary ───────────────────────────────────────────────────────────────
    summary = thesis.get("summary", "")
    if summary:
        st.markdown(f"""
        <div style="background:rgba(0,212,255,0.06);border-left:3px solid #00d4ff;
                    border-radius:0 8px 8px 0;padding:14px 18px;margin-bottom:18px;
                    color:#cbd5e1;font-size:14px;line-height:1.7;">
            {summary}
        </div>
        """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 2 — Metrics grid
    # ════════════════════════════════════════════════════════════════════════
    st.markdown("<div style='font-size:11px;text-transform:uppercase;letter-spacing:0.1em;color:#64748b;margin:4px 0 10px;'>Fundamental Metrics</div>", unsafe_allow_html=True)

    val_data = fund.get("valuation", {})
    prof_data = fund.get("profitability", {})
    health_data = fund.get("financial_health", {})
    growth_data = fund.get("growth", {})
    income_data = fund.get("income", {})

    cards_row1 = [
        ("P/E (TTM)", _fmt(val_data.get("pe_ratio"), suffix="x"), None, None),
        ("Fwd P/E", _fmt(val_data.get("forward_pe"), suffix="x"), None, None),
        ("P/B", _fmt(val_data.get("pb_ratio"), suffix="x"), None, None),
        ("EV/EBITDA", _fmt(val_data.get("ev_ebitda"), suffix="x"), None, None),
        ("PEG", _fmt(val_data.get("peg_ratio")), None, None),
        ("Beta", _fmt(p.get("beta")), None, None),
    ]
    cards_row2 = [
        ("Gross Margin", _fmt(prof_data.get("gross_margin"), suffix="%"), None, _color_val(prof_data.get("gross_margin"))),
        ("Net Margin", _fmt(prof_data.get("net_margin"), suffix="%"), None, _color_val(prof_data.get("net_margin"))),
        ("Op. Margin", _fmt(prof_data.get("operating_margin"), suffix="%"), None, _color_val(prof_data.get("operating_margin"))),
        ("ROE", _fmt(prof_data.get("roe"), suffix="%"), None, _color_val(prof_data.get("roe"))),
        ("ROA", _fmt(prof_data.get("roa"), suffix="%"), None, _color_val(prof_data.get("roa"))),
        ("Div. Yield", _fmt(p.get("dividend_yield"), suffix="%"), None, None),
    ]
    cards_row3 = [
        ("Current Ratio", _fmt(health_data.get("current_ratio")), None, _color_val(health_data.get("current_ratio"))),
        ("D/E Ratio", _fmt(health_data.get("debt_equity")), None, _color_val(health_data.get("debt_equity"), good_high=False)),
        ("Free Cash Flow", _fmt_b(health_data.get("free_cashflow")), None, _color_val(health_data.get("free_cashflow"))),
        ("Revenue", _fmt_b(income_data.get("revenue")), None, None),
        ("Net Income", _fmt_b(income_data.get("net_income")), None, _color_val(income_data.get("net_income"))),
        ("Rev Growth", _fmt(growth_data.get("revenue_growth"), suffix="%"), None, _color_val(growth_data.get("revenue_growth"))),
    ]

    for row in [cards_row1, cards_row2, cards_row3]:
        cols = st.columns(6)
        for col, (label, value, sub, color) in zip(cols, row):
            col.markdown(_metric_card(label, value, sub, color), unsafe_allow_html=True)
        st.markdown("")

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 3 — Bull / Bear + Catalysts
    # ════════════════════════════════════════════════════════════════════════
    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 2, 1.5])

    with c1:
        bull_case = thesis.get("bull_case", [])
        items = "".join(
            f"<li style='margin-bottom:8px;line-height:1.5;'>{pt}</li>"
            for pt in bull_case
        )
        st.markdown(f"""
        <div style="background:#0a1f14;border:1px solid #00d084;border-radius:10px;padding:16px 18px;height:100%;">
            <div style="font-size:12px;font-weight:700;color:#00d084;text-transform:uppercase;
                        letter-spacing:0.08em;margin-bottom:10px;">🟢 Bull Case</div>
            <ul style="color:#cbd5e1;font-size:13px;padding-left:18px;margin:0;">{items}</ul>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        bear_case = thesis.get("bear_case", [])
        items = "".join(
            f"<li style='margin-bottom:8px;line-height:1.5;'>{pt}</li>"
            for pt in bear_case
        )
        st.markdown(f"""
        <div style="background:#1f0a0a;border:1px solid #ff4d4d;border-radius:10px;padding:16px 18px;height:100%;">
            <div style="font-size:12px;font-weight:700;color:#ff4d4d;text-transform:uppercase;
                        letter-spacing:0.08em;margin-bottom:10px;">🔴 Bear Case</div>
            <ul style="color:#cbd5e1;font-size:13px;padding-left:18px;margin:0;">{items}</ul>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        catalysts = thesis.get("catalysts", [])
        risks = thesis.get("key_risks", [])
        cat_items = "".join(f"<li style='margin-bottom:6px;'>{c}</li>" for c in catalysts)
        risk_items = "".join(
            f"<span style='background:#1e2d3d;color:#94a3b8;border-radius:4px;padding:3px 8px;"
            f"font-size:11px;display:inline-block;margin:3px 2px;'>{r}</span>"
            for r in risks
        )
        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1e2d3d;border-radius:10px;padding:16px 18px;">
            <div style="font-size:12px;font-weight:700;color:#fbbf24;text-transform:uppercase;
                        letter-spacing:0.08em;margin-bottom:8px;">⚡ Catalysts</div>
            <ul style="color:#cbd5e1;font-size:12px;padding-left:16px;margin:0 0 14px;">{cat_items}</ul>
            <div style="font-size:12px;font-weight:700;color:#94a3b8;text-transform:uppercase;
                        letter-spacing:0.08em;margin-bottom:8px;">⚠️ Key Risks</div>
            <div>{risk_items}</div>
        </div>
        """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 4 — Analyst target chart
    # ════════════════════════════════════════════════════════════════════════
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    tl = analyst.get("target_low")
    tm = analyst.get("target_mean")
    th = analyst.get("target_high")
    if tm and tl and th:
        fig = create_analyst_target_chart(ticker, current_price, tl, tm, th)
        st.plotly_chart(fig, use_container_width=True)

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 5 — Valuation comment + Full thesis
    # ════════════════════════════════════════════════════════════════════════
    val_comment = thesis.get("valuation_comment", "")
    full_thesis = thesis.get("full_thesis", "")

    if val_comment:
        st.markdown(f"""
        <div style="background:#111827;border:1px solid #1e2d3d;border-radius:8px;
                    padding:14px 18px;margin-bottom:14px;">
            <div style="font-size:11px;text-transform:uppercase;letter-spacing:0.08em;
                        color:#64748b;margin-bottom:6px;">Valuation Comment</div>
            <div style="color:#cbd5e1;font-size:13px;line-height:1.7;">{val_comment}</div>
        </div>
        """, unsafe_allow_html=True)

    if full_thesis:
        with st.expander("📄 Full Investment Thesis (AI-Generated)", expanded=True):
            for para in full_thesis.split("\n\n"):
                if para.strip():
                    st.markdown(
                        f"<p style='color:#cbd5e1;font-size:14px;line-height:1.8;margin-bottom:14px;'>{para.strip()}</p>",
                        unsafe_allow_html=True,
                    )

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 6 — Company description
    # ════════════════════════════════════════════════════════════════════════
    desc = fund.get("description", "")
    if desc:
        with st.expander("ℹ️ Company Overview", expanded=False):
            st.markdown(
                f"<p style='color:#94a3b8;font-size:13px;line-height:1.8;'>{desc}</p>",
                unsafe_allow_html=True,
            )
            info_cols = st.columns(4)
            info_cols[0].metric("Employees", f"{fund.get('employees') or 'N/A':,}" if fund.get("employees") else "N/A")
            info_cols[1].metric("Country", fund.get("country", "N/A"))
            info_cols[2].metric("Market Cap", _fmt_b(p.get("market_cap")))
            info_cols[3].metric("Enterprise Value", _fmt_b(p.get("enterprise_value")))
