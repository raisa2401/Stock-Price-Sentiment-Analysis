import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import plotly.graph_objects as go
from utils import (fetch_stock_data, get_live_price, get_currency_symbol,
                   COLORS, skeleton_cards, skeleton_chart, render_sticky_bar)


def render(stock_symbols, selected_period, selected_period_label):
    st.markdown("""
    <div class="page-title">MARKET DATA</div>
    <div class="page-subtitle">REAL-TIME PRICES · PRICE CHART · EXPORT DATA</div>
    """, unsafe_allow_html=True)

    # ── FETCH DATA ──
    all_data, all_close = {}, {}

    # Show skeletons while loading
    loading_placeholder = st.empty()
    with loading_placeholder.container():
        st.markdown('<div class="sec-hdr"><div class="sec-num">01</div><div class="sec-ttl">LOADING PRICES...</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
        skeleton_cards(min(len(stock_symbols), 5))
        st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">02</div><div class="sec-ttl">LOADING CHARTS...</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
        skeleton_chart()

    with st.spinner(""):
        for sym in stock_symbols:
            try:
                d = fetch_stock_data(sym, selected_period)
                if d.empty: st.warning(f"No data for {sym}."); continue
                if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
                d.index = pd.to_datetime(d.index); d = d.sort_index().ffill()
                all_data[sym] = d; all_close[sym] = d["Close"]
            except Exception as e:
                st.warning(f"Failed to fetch {sym}: {e}")

    loading_placeholder.empty()

    if not all_data:
        st.error("Could not load data for any symbol."); return

    # currency
    currency_map = {sym: get_currency_symbol(sym) for sym in all_data}

    # ════════ PRICE CARDS ════════
    st.markdown('<div class="sec-hdr"><div class="sec-num">01</div><div class="sec-ttl">LIVE PRICES</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

    price_cols = st.columns(len(all_data))
    summary_rows = []
    for col, (sym, d) in zip(price_cols, all_data.items()):
        curr = currency_map.get(sym, "$")
        live_data = get_live_price(sym)
        if live_data:
            latest = live_data["price"]; change = live_data["change"]; pct = live_data["pct"]
            price_label = "LIVE PRICE · updates 60s"; label_color = "#00ff88"
        else:
            close = d["Close"]; latest = float(close.iloc[-1]); prev = float(close.iloc[-2])
            change = latest - prev; pct = (change / prev) * 100
            price_label = f"LAST CLOSE · {selected_period_label}"; label_color = "#3d6080"
        dr = "up" if change >= 0 else "down"
        arrow = "▲" if change >= 0 else "▼"

        # extra stats
        try:
            info = {}
            high_52 = float(d["High"].tail(252).max())
            low_52 = float(d["Low"].tail(252).min())
        except: high_52 = low_52 = None

        col.markdown(
            f"<div class='price-card {dr}'>"
            f"<div class='pc-sym'>{sym}</div>"
            f"<div class='pc-price'>{curr}{latest:,.2f}</div>"
            f"<div class='pc-chg {dr}'>{arrow} {curr}{change:+.2f} &nbsp;({pct:+.2f}%)</div>"
            f"<div class='pc-lbl' style='color:{label_color};'>{price_label}</div>"
            + (f"<div style='margin-top:8px;display:flex;gap:12px;'>"
               f"<span style='font-family:var(--mono);font-size:0.65rem;color:#3d6080;'>52W H <span style='color:#00ff88;'>{curr}{high_52:,.2f}</span></span>"
               f"<span style='font-family:var(--mono);font-size:0.65rem;color:#3d6080;'>52W L <span style='color:#ff1744;'>{curr}{low_52:,.2f}</span></span>"
               f"</div>" if high_52 else "")
            + "</div>",
            unsafe_allow_html=True
        )
        summary_rows.append({"Symbol": sym, "Score": 0, "Action": "HOLD"})

    # ════════ PRICE CHART ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">02</div><div class="sec-ttl">PRICE CHART</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

    ch1, ch2 = st.columns([5, 3])
    with ch1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        if len(stock_symbols) > 1:
            # --- Multi-symbol normalized comparison ---
            fig = go.Figure()
            for i, (sym, close) in enumerate(all_close.items()):
                norm = (close / close.iloc[0]) * 100
                fig.add_trace(go.Scatter(
                    x=norm.index, y=norm.round(2),
                    name=sym, line=dict(color=COLORS[i % len(COLORS)], width=2),
                    hovertemplate=f"<b>{sym}</b><br>Date: %{{x|%b %d, %Y}}<br>Value: %{{y:.2f}}<extra></extra>"
                ))
            fig.update_layout(
                title=dict(text=f"NORMALIZED PRICE COMPARISON — BASE 100  [{selected_period_label}]",
                           font=dict(color="#cde4ff", size=11, family="JetBrains Mono")),
                paper_bgcolor="#060d1a", plot_bgcolor="#060d1a",
                font=dict(color="#3d6080", family="JetBrains Mono"),
                xaxis=dict(gridcolor="#0e2040", showgrid=True, tickformat="%b '%y"),
                yaxis=dict(gridcolor="#0e2040", showgrid=True),
                legend=dict(bgcolor="#0b1929", bordercolor="#1a3560", borderwidth=1),
                hovermode="x unified",
                height=340, margin=dict(l=10, r=10, t=40, b=10)
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        else:
            # --- Single-symbol: Apple-style chart ---
            sym = list(all_data.keys())[0]
            d = all_data[sym].copy()
            close = d["Close"]
            curr = currency_map.get(sym, "$")

            latest_price = float(close.iloc[-1])
            first_price  = float(close.iloc[0])
            change       = latest_price - first_price
            is_up        = change >= 0

            line_color = "#00ff88" if is_up else "#ff1744"
            fill_color = "rgba(0,255,136,0.08)" if is_up else "rgba(255,23,68,0.08)"

            fig = go.Figure()

            # Subtle reference line at open price
            fig.add_hline(
                y=first_price,
                line=dict(color="rgba(255,255,255,0.08)", width=1, dash="dot"),
            )

            # Area fill + line
            fig.add_trace(go.Scatter(
                x=d.index,
                y=close.round(2),
                name="Price",
                mode="lines",
                line=dict(color=line_color, width=2),
                fill="tozeroy",
                fillcolor=fill_color,
                hovertemplate=f"{curr}%{{y:,.2f}}<extra></extra>",
            ))

            # Tight Y-axis range
            y_range_pad = (close.max() - close.min()) * 0.15 or close.mean() * 0.005
            y_min = close.min() - y_range_pad
            y_max = close.max() + y_range_pad

            tick_fmt = "%I:%M %p" if selected_period == "1d" else "%b %d"

            fig.update_layout(
                paper_bgcolor="#060d1a",
                plot_bgcolor="#060d1a",
                font=dict(color="#3d6080", family="JetBrains Mono", size=10),
                xaxis=dict(
                    gridcolor="#0e2040",
                    showgrid=False,
                    zeroline=False,
                    tickformat=tick_fmt,
                    tickfont=dict(color="#3d6080", size=10),
                    showline=False,
                ),
                yaxis=dict(
                    gridcolor="#0e2040",
                    showgrid=True,
                    zeroline=False,
                    range=[y_min, y_max],
                    tickprefix=curr,
                    tickfont=dict(color="#3d6080", size=10),
                    side="right",
                    showline=False,
                    tickformat=",.2f",
                    nticks=5,
                ),
                hovermode="x unified",
                hoverlabel=dict(
                    bgcolor="#0b1929",
                    bordercolor="#1a3560",
                    font=dict(color="#cde4ff", family="JetBrains Mono", size=11),
                ),
                showlegend=False,
                height=280,
                margin=dict(l=0, r=60, t=20, b=30),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            # ── Stats grid below chart (Apple-style) ──
            try:
                info_stats = {
                    "Open":     f"{curr}{float(d['Open'].iloc[0]):,.2f}",
                    "Day High": f"{curr}{float(d['High'].max()):,.2f}",
                    "Day Low":  f"{curr}{float(d['Low'].min()):,.2f}",
                    "Volume":   f"{d['Volume'].iloc[-1]/1e6:.1f}M" if "Volume" in d.columns else "—",
                    "52W High": f"{curr}{float(d['High'].tail(252).max()):,.2f}",
                    "52W Low":  f"{curr}{float(d['Low'].tail(252).min()):,.2f}",
                }
            except:
                info_stats = {}

            if info_stats:
                stat_cols = st.columns(3)
                for i, (k, v) in enumerate(info_stats.items()):
                    stat_cols[i % 3].markdown(
                        f"<div style='display:flex;justify-content:space-between;"
                        f"padding:5px 0;border-bottom:1px solid #0e2040;"
                        f"font-family:var(--mono,monospace);'>"
                        f"<span style='color:#3d6080;font-size:0.7rem;'>{k}</span>"
                        f"<span style='color:#cde4ff;font-size:0.7rem;font-weight:600;'>{v}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )

        st.markdown('</div>', unsafe_allow_html=True)

    # ════════ EXPORT ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">03</div><div class="sec-ttl">EXPORT DATA</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
    exp_cols = st.columns(len(all_data))
    for col, (sym, d) in zip(exp_cols, all_data.items()):
        csv = d.reset_index().to_csv(index=False)
        col.download_button(
            label=f"⬇  {sym} CSV",
            data=csv,
            file_name=f"{sym}_{selected_period}_data.csv",
            mime="text/csv",
        )

    # Pull stored signals for sticky bar from session if available
    if "summary_rows" in st.session_state:
        render_sticky_bar(st.session_state["summary_rows"])
