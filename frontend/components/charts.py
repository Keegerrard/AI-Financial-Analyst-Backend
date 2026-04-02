"""Professional chart creation functions — Bloomberg terminal aesthetic."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Design tokens ─────────────────────────────────────────────────────────────
BG = "#0a0e1a"
CARD_BG = "#111827"
GRID = "#1e2d3d"
TEXT = "#e2e8f0"
TEXT_DIM = "#64748b"
GAIN = "#00d084"
LOSS = "#ff4d4d"
ACCENT = "#00d4ff"
GOLD = "#fbbf24"

PALETTE = [ACCENT, GOLD, "#a78bfa", "#f97316", "#34d399", "#f472b6"]

BASE_LAYOUT = dict(
    paper_bgcolor=BG,
    plot_bgcolor=CARD_BG,
    font=dict(family="'Inter', 'Segoe UI', monospace", color=TEXT, size=12),
    xaxis=dict(
        gridcolor=GRID,
        linecolor=GRID,
        tickfont=dict(color=TEXT_DIM),
        showspikes=True,
        spikecolor=TEXT_DIM,
        spikethickness=1,
    ),
    yaxis=dict(
        gridcolor=GRID,
        linecolor=GRID,
        tickfont=dict(color=TEXT_DIM),
        showspikes=True,
        spikecolor=TEXT_DIM,
        spikethickness=1,
    ),
    hovermode="x unified",
    hoverlabel=dict(bgcolor=CARD_BG, font_color=TEXT, bordercolor=GRID),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        bordercolor=GRID,
        borderwidth=1,
        font=dict(color=TEXT_DIM),
    ),
)


def _apply_base(fig, title="", height=500):
    layout = dict(**BASE_LAYOUT, title=dict(text=title, font=dict(color=TEXT, size=14), x=0.01), height=height)
    fig.update_layout(**layout)
    return fig


# ── Candlestick + Volume (the main chart) ────────────────────────────────────

def create_candlestick_chart(data, ticker=""):
    """Professional candlestick chart with volume subplot."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.75, 0.25],
        vertical_spacing=0.02,
    )

    closes = data.get("close", [])
    opens = data.get("open", [])
    highs = data.get("high", [])
    lows = data.get("low", [])
    volumes = data.get("volume", [])
    dates = data.get("dates", [])

    # Candle colors
    candle_colors = [GAIN if c >= o else LOSS for c, o in zip(closes, opens)]

    fig.add_trace(
        go.Candlestick(
            x=dates,
            open=opens,
            high=highs,
            low=lows,
            close=closes,
            increasing=dict(line=dict(color=GAIN, width=1), fillcolor=GAIN),
            decreasing=dict(line=dict(color=LOSS, width=1), fillcolor=LOSS),
            name="Price",
            showlegend=False,
        ),
        row=1, col=1,
    )

    # 20-day MA overlay
    if len(closes) >= 20:
        ma20 = [
            sum(closes[max(0, i - 19):i + 1]) / min(i + 1, 20)
            for i in range(len(closes))
        ]
        fig.add_trace(
            go.Scatter(
                x=dates, y=ma20,
                mode="lines",
                line=dict(color=GOLD, width=1.5, dash="dot"),
                name="MA20",
                opacity=0.8,
            ),
            row=1, col=1,
        )

    # Volume bars
    fig.add_trace(
        go.Bar(
            x=dates,
            y=volumes,
            marker_color=candle_colors,
            marker_line_width=0,
            opacity=0.6,
            name="Volume",
            showlegend=False,
        ),
        row=2, col=1,
    )

    _apply_base(fig, title=f"  {ticker}  Price & Volume", height=560)
    fig.update_layout(xaxis_rangeslider_visible=False)
    fig.update_yaxes(tickprefix="$", row=1, col=1)
    fig.update_yaxes(
        tickformat=".2s",
        title_text="Vol",
        title_font=dict(color=TEXT_DIM, size=10),
        row=2, col=1,
    )
    fig.update_xaxes(row=2, col=1, showgrid=False)
    return fig


def create_line_chart(data, ticker=""):
    """Clean area/line chart for price trends."""
    dates = data.get("dates", [])
    closes = data.get("close", [])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dates, y=closes,
            mode="lines",
            line=dict(color=ACCENT, width=2),
            fill="tozeroy",
            fillcolor="rgba(0,212,255,0.07)",
            name="Close",
        )
    )
    _apply_base(fig, title=f"  {ticker}  Price", height=400)
    fig.update_yaxes(tickprefix="$")
    return fig


def create_volume_chart(data, ticker=""):
    """Standalone volume bar chart."""
    dates = data.get("dates", [])
    volumes = data.get("volume", [])

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=dates, y=volumes,
            marker_color=ACCENT,
            marker_line_width=0,
            opacity=0.75,
            name="Volume",
        )
    )
    _apply_base(fig, title=f"  {ticker}  Trading Volume", height=350)
    fig.update_yaxes(tickformat=".2s")
    return fig


def create_dividend_chart(data, ticker=""):
    """Dividend history bar chart."""
    dates = data.get("dates", [])
    dividends = data.get("dividends", [])

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=dates, y=dividends,
            marker_color=GOLD,
            marker_line_width=0,
            name="Dividend",
        )
    )
    _apply_base(fig, title=f"  {ticker}  Dividend History", height=350)
    fig.update_yaxes(tickprefix="$")
    return fig


# ── Comparison charts ─────────────────────────────────────────────────────────

def create_comparison_chart(data):
    """Multi-stock absolute price comparison."""
    fig = go.Figure()
    for idx, (ticker, sd) in enumerate(data.items()):
        fig.add_trace(
            go.Scatter(
                x=sd["dates"], y=sd["close"],
                mode="lines",
                name=ticker,
                line=dict(color=PALETTE[idx % len(PALETTE)], width=2),
            )
        )
    _apply_base(fig, title="  Price Comparison")
    fig.update_yaxes(tickprefix="$")
    return fig


def create_performance_comparison(data):
    """Normalised % return comparison from start of period."""
    fig = go.Figure()
    for idx, (ticker, sd) in enumerate(data.items()):
        closes = sd.get("close", [])
        if not closes:
            continue
        base = closes[0]
        pct = [(c / base - 1) * 100 for c in closes]
        fig.add_trace(
            go.Scatter(
                x=sd["dates"], y=pct,
                mode="lines",
                name=ticker,
                line=dict(color=PALETTE[idx % len(PALETTE)], width=2),
            )
        )
    fig.add_hline(y=0, line_dash="dash", line_color=TEXT_DIM, line_width=1)
    _apply_base(fig, title="  Relative Performance (% Return)")
    fig.update_yaxes(ticksuffix="%")
    return fig


def create_volume_comparison(data):
    """Grouped volume comparison bar chart."""
    fig = go.Figure()
    for idx, (ticker, sd) in enumerate(data.items()):
        fig.add_trace(
            go.Bar(
                x=sd["dates"], y=sd["volume"],
                name=ticker,
                marker_color=PALETTE[idx % len(PALETTE)],
                opacity=0.75,
            )
        )
    _apply_base(fig, title="  Volume Comparison")
    fig.update_layout(barmode="group")
    fig.update_yaxes(tickformat=".2s")
    return fig


def create_metrics_comparison(data):
    """Grouped bar chart comparing key fundamental metrics."""
    tickers = list(data.keys())
    metrics = ["pe_ratio", "pb_ratio", "market_cap_b", "dividend_yield"]
    labels = ["P/E Ratio", "P/B Ratio", "Mkt Cap ($B)", "Div. Yield (%)"]

    fig = go.Figure()
    for idx, (metric, label) in enumerate(zip(metrics, labels)):
        vals = [data[t].get(metric) or 0 for t in tickers]
        fig.add_trace(
            go.Bar(
                name=label,
                x=tickers,
                y=vals,
                text=[f"{v:.2f}" for v in vals],
                textposition="outside",
                textfont=dict(color=TEXT, size=11),
                marker_color=PALETTE[idx % len(PALETTE)],
            )
        )
    _apply_base(fig, title="  Key Metrics Comparison")
    fig.update_layout(barmode="group")
    return fig


def create_scatter_plot(data):
    """Scatter plot showing correlation between two stocks."""
    fig = go.Figure()
    tickers = list(data.keys())
    if len(tickers) < 2:
        return fig
    t1, t2 = tickers[0], tickers[1]
    p1 = data[t1].get("close", [])
    p2 = data[t2].get("close", [])
    n = min(len(p1), len(p2))
    p1, p2 = p1[:n], p2[:n]

    fig.add_trace(
        go.Scatter(
            x=p1, y=p2,
            mode="markers",
            marker=dict(
                size=7,
                color=list(range(n)),
                colorscale=[[0, LOSS], [0.5, GOLD], [1, GAIN]],
                showscale=True,
                colorbar=dict(title="Time →", tickfont=dict(color=TEXT_DIM)),
            ),
            hovertemplate=f"{t1}: $%{{x:.2f}}<br>{t2}: $%{{y:.2f}}<extra></extra>",
        )
    )

    # Trend line
    if n > 1:
        import statistics
        x_mean = statistics.mean(p1)
        y_mean = statistics.mean(p2)
        num = sum((x - x_mean) * (y - y_mean) for x, y in zip(p1, p2))
        den = sum((x - x_mean) ** 2 for x in p1) or 1
        slope = num / den
        intercept = y_mean - slope * x_mean
        trend = [slope * x + intercept for x in p1]
        fig.add_trace(
            go.Scatter(
                x=p1, y=trend,
                mode="lines",
                line=dict(color=ACCENT, dash="dash", width=1.5),
                name="Trend",
            )
        )

    _apply_base(fig, title=f"  Scatter: {t1} vs {t2}")
    fig.update_xaxes(title_text=f"{t1} ($)", tickprefix="$")
    fig.update_yaxes(title_text=f"{t2} ($)", tickprefix="$")
    return fig


def create_correlation_heatmap(data):
    """Correlation heatmap for multiple stocks."""
    import pandas as pd

    df = pd.DataFrame({t: sd.get("close", []) for t, sd in data.items()})
    corr = df.corr().round(2)

    fig = go.Figure(
        data=go.Heatmap(
            z=corr.values,
            x=list(corr.columns),
            y=list(corr.columns),
            colorscale=[[0, LOSS], [0.5, "#1e2d3d"], [1, GAIN]],
            zmid=0,
            text=corr.values,
            texttemplate="%{text:.2f}",
            textfont=dict(size=13, color=TEXT),
            colorbar=dict(tickfont=dict(color=TEXT_DIM)),
        )
    )
    _apply_base(fig, title="  Correlation Matrix", height=420)
    return fig


def create_analyst_target_chart(ticker, current_price, target_low, target_mean, target_high):
    """Visual analyst price target range chart."""
    fig = go.Figure()

    # Range bar (low to high)
    fig.add_trace(
        go.Bar(
            x=[ticker],
            y=[(target_high or 0) - (target_low or 0)],
            base=[target_low or 0],
            marker_color="rgba(0,212,255,0.25)",
            marker_line_color=ACCENT,
            marker_line_width=1.5,
            name="Target Range",
            width=0.3,
        )
    )
    # Mean target marker
    if target_mean:
        fig.add_hline(
            y=target_mean,
            line_color=GOLD,
            line_dash="dash",
            line_width=1.5,
            annotation_text=f"  Mean ${target_mean:.2f}",
            annotation_font_color=GOLD,
        )
    # Current price line
    if current_price:
        fig.add_hline(
            y=current_price,
            line_color=ACCENT,
            line_width=2,
            annotation_text=f"  Current ${current_price:.2f}",
            annotation_font_color=ACCENT,
        )

    _apply_base(fig, title="  Analyst Price Targets", height=300)
    fig.update_yaxes(tickprefix="$")
    return fig
