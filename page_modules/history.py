import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import pytz
from datetime import datetime
from utils import (
    load_history, load_news_from_db, load_reddit_from_db,
    clear_history, COLORS, render_sticky_bar
)

IST = pytz.timezone('Asia/Kolkata')


def render(stock_symbols):
    st.markdown("""
    <style>
    .stButton>button {
        background:#0a1f38!important;
        border:1px solid #1a3560!important;
        border-radius:6px!important;
        color:#cde4ff!important;
        -webkit-text-fill-color:#cde4ff!important;
        font-family:'JetBrains Mono',monospace!important;
        font-size:0.72rem!important;
        letter-spacing:0.1em!important;
        width:100%!important;
    }
    .stButton>button:hover {
        border-color:#ff1744!important;
        color:#ff1744!important;
        -webkit-text-fill-color:#ff1744!important;
        box-shadow:0 0 8px rgba(255,23,68,0.15)!important;
    }
    .stAlert, div[data-testid="stAlert"] {
        background:#0a1f38!important;
        border:1px solid #1a3560!important;
        border-radius:6px!important;
    }
    div[data-testid="stAlert"] p, div[data-testid="stAlert"] span {
        color:#cde4ff!important;
        -webkit-text-fill-color:#cde4ff!important;
        font-family:'JetBrains Mono',monospace!important;
        font-size:0.72rem!important;
    }
    .stDownloadButton>button {
        background:rgba(0,245,255,0.08)!important;
        border:1px solid #1a3560!important;
        color:#00f5ff!important;
        -webkit-text-fill-color:#00f5ff!important;
        font-family:'JetBrains Mono',monospace!important;
        font-size:0.72rem!important;
        border-radius:6px!important;
    }
    .stDownloadButton>button:hover {
        border-color:#00f5ff!important;
        box-shadow:0 0 8px rgba(0,245,255,0.2)!important;
    }
    </style>
    <div class="page-title">HISTORICAL SENTIMENT</div>
    <div class="page-subtitle">SCORE TRENDS OVER TIME · CACHED NEWS & REDDIT DATA</div>
    """, unsafe_allow_html=True)

    summary_rows = st.session_state.get("summary_rows", [])
    has_history = any(len(load_history(s)) > 0 for s in stock_symbols)

    if not has_history:
        st.markdown("""
        <div style="background:#0b1929;border:1px solid #0e2040;border-left:3px solid #00f5ff;
            border-radius:8px;padding:1.2rem 1.6rem;font-family:'JetBrains Mono',monospace;
            font-size:0.72rem;color:#3d6080;line-height:2.0;">
            No historical data yet.<br>
            Scores are saved each time you run the <strong style='color:#cde4ff;'>Sentiment</strong> page.<br>
            Refresh a few times to start building trends.
        </div>""", unsafe_allow_html=True)
    else:
        # ════════ TREND CHART — Interactive Plotly ════════
        st.markdown('<div class="sec-hdr"><div class="sec-num">01</div><div class="sec-ttl">SENTIMENT SCORE OVER TIME</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

        fig = go.Figure()

        for i, sym in enumerate(stock_symbols):
            entries = load_history(sym)
            if not entries:
                continue
            dates  = [datetime.strptime(e["run_at"], "%Y-%m-%d %H:%M:%S") for e in entries]
            scores = [e["score"] for e in entries]
            action_labels = ["BUY" if s > 0.1 else ("SELL" if s < -0.1 else "HOLD") for s in scores]

            fig.add_trace(go.Scatter(
                x=dates, y=scores,
                name=sym,
                mode="lines+markers",
                line=dict(color=COLORS[i % len(COLORS)], width=2),
                marker=dict(size=7, color=COLORS[i % len(COLORS)],
                            line=dict(color="#0b1929", width=1.5)),
                fill="tozeroy",
                fillcolor=f"rgba({int(COLORS[i%len(COLORS)][1:3],16)},"
                          f"{int(COLORS[i%len(COLORS)][3:5],16)},"
                          f"{int(COLORS[i%len(COLORS)][5:7],16)},0.05)",
                customdata=list(zip(action_labels, scores)),
                hovertemplate=(
                    f"<b>{sym}</b><br>"
                    "Date: <b>%{x|%b %d, %Y %H:%M}</b><br>"
                    "Score: <b>%{y:+.4f}</b><br>"
                    "Signal: <b>%{customdata[0]}</b>"
                    "<extra></extra>"
                )
            ))

        # BUY / SELL threshold lines
        fig.add_hline(y=0.1,  line=dict(color="#00ff88", width=1.2, dash="dash"),
                      annotation_text="BUY +0.10",
                      annotation_position="top right",
                      annotation_font=dict(color="#00ff88", size=10, family="JetBrains Mono"))
        fig.add_hline(y=-0.1, line=dict(color="#ff1744", width=1.2, dash="dash"),
                      annotation_text="SELL -0.10",
                      annotation_position="bottom right",
                      annotation_font=dict(color="#ff1744", size=10, family="JetBrains Mono"))
        fig.add_hline(y=0, line=dict(color="#3d6080", width=0.5))

        fig.update_layout(
            title=dict(text="SENTIMENT SCORE OVER TIME",
                       font=dict(color="#cde4ff", size=12, family="JetBrains Mono")),
            paper_bgcolor="#060d1a",
            plot_bgcolor="#060d1a",
            font=dict(color="#3d6080", family="JetBrains Mono"),
            xaxis=dict(gridcolor="#0e2040", tickfont=dict(color="#3d6080")),
            yaxis=dict(gridcolor="#0e2040", range=[-1, 1],
                       title=dict(text="Weighted Sentiment Score",
                                  font=dict(color="#3d6080")),
                       tickfont=dict(color="#3d6080")),
            legend=dict(bgcolor="#0b1929", bordercolor="#1a3560", borderwidth=1,
                        font=dict(color="#cde4ff")),
            hoverlabel=dict(bgcolor="#0b1929", bordercolor="#1a3560",
                            font=dict(color="#cde4ff", family="JetBrains Mono", size=12)),
            hovermode="x unified",
            height=380,
            margin=dict(l=10, r=10, t=50, b=20),
        )

        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

        # ════════ HISTORY TABLE ════════
        st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">02</div><div class="sec-ttl">SENTIMENT HISTORY DATABASE</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

        all_entries = []
        for sym in stock_symbols:
            for e in load_history(sym):
                signal = "BUY" if e["score"] > 0.1 else ("SELL" if e["score"] < -0.1 else "HOLD")
                all_entries.append({
                    "Symbol": sym,
                    "Date": e["date"],
                    "Time (IST)": e["time"],
                    "Score": e["score"],
                    "Signal": signal
                })

        if all_entries:
            df_hist = pd.DataFrame(all_entries).sort_values("Date", ascending=False)
            st.dataframe(df_hist, use_container_width=True, hide_index=True)
            csv_hist = df_hist.to_csv(index=False)
            st.download_button("⬇  Export History CSV", csv_hist,
                               "nexus_sentiment_history.csv", "text/csv", key="hist_export")

        # clear buttons
        clear_cols = st.columns(len(stock_symbols) + 1)
        for i, sym in enumerate(stock_symbols):
            if clear_cols[i].button(f"🗑 Clear {sym}", key=f"clear_{sym}"):
                clear_history(sym)
                st.success(f"Cleared history for {sym}.")
                st.rerun()
        if clear_cols[-1].button("🗑 Clear ALL"):
            clear_history()
            st.success("All history cleared.")
            st.rerun()

    # ════════ CACHED NEWS ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">03</div><div class="sec-ttl">CACHED NEWS</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
    for sym in stock_symbols:
        rows = load_news_from_db(sym)
        if rows:
            with st.expander(f"◈  {sym} — {len(rows)} articles"):
                df_n = pd.DataFrame(rows)
                st.dataframe(df_n, use_container_width=True, hide_index=True)
                csv_n = df_n.to_csv(index=False)
                st.download_button(f"⬇  {sym} News CSV", csv_n,
                                   f"{sym}_news_cache.csv", "text/csv", key=f"nc_{sym}")

    # ════════ CACHED REDDIT ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">04</div><div class="sec-ttl">CACHED REDDIT POSTS</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
    for sym in stock_symbols:
        rows = load_reddit_from_db(sym)
        if rows:
            with st.expander(f"◈  {sym} — {len(rows)} posts"):
                df_r = pd.DataFrame(rows)
                st.dataframe(df_r, use_container_width=True, hide_index=True)
                csv_r = df_r.to_csv(index=False)
                st.download_button(f"⬇  {sym} Reddit CSV", csv_r,
                                   f"{sym}_reddit_cache.csv", "text/csv", key=f"rc_{sym}")

    if summary_rows:
        render_sticky_bar(summary_rows)
