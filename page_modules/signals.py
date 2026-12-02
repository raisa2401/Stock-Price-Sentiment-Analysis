import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from utils import (
    fetch_news, fetch_google_news, fetch_reddit,
    compute_weighted_sentiment, compute_reddit_sentiment,
    load_news_from_db, load_reddit_from_db,
    COLORS, render_sticky_bar
)


def render(stock_symbols):
    st.markdown("""
    <div class="page-title">SIGNAL OVERVIEW</div>
    <div class="page-subtitle">COMPOSITE BUY / HOLD / SELL RATINGS ACROSS YOUR WATCHLIST</div>
    """, unsafe_allow_html=True)

    summary_rows = st.session_state.get("summary_rows", [])

    if not summary_rows:
        st.info("Run the **Sentiment** page first to generate signals, or click **Compute Now** below.")
        if st.button("⚡  Compute Signals Now"):
            st.session_state["force_compute"] = True
            st.rerun()
        return

    # ════════ SIGNAL CARDS ════════
    st.markdown('<div class="sec-hdr"><div class="sec-num">01</div><div class="sec-ttl">LIVE SIGNALS</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

    sig_cols = st.columns(len(summary_rows))
    for col, row in zip(sig_cols, summary_rows):
        sc = row["Score"]; action = row["Action"]
        sc_color = "#00ff88" if action == "BUY" else ("#ff1744" if action == "SELL" else "#ffab00")
        col.markdown(f"""
        <div class="signal-card {action.lower()}">
            <div class="signal-sym">{row['Symbol']}</div>
            <div class="signal-score" style="color:{sc_color};">{sc:+.2f}</div>
            <div><span class="action-pill {action}">{action}</span></div>
            <div style="margin-top:10px;font-family:'JetBrains Mono',monospace;font-size:0.62rem;color:#3d6080;">
                Positive {row.get('Positive',0)} · Negative {row.get('Negative',0)}
            </div>
        </div>""", unsafe_allow_html=True)

    # ════════ SENTIMENT DISTRIBUTION ════════
    if any(r.get("Labels") for r in summary_rows):
        st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">02</div><div class="sec-ttl">SENTIMENT DISTRIBUTION</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)
        dist_cols = st.columns(len(summary_rows))
        for col, row in zip(dist_cols, summary_rows):
            if not row.get("Labels"): continue
            df_l = pd.DataFrame(row["Labels"], columns=["Sentiment"])
            counts = df_l["Sentiment"].value_counts().reindex(["Positive", "Neutral", "Negative"]).fillna(0)
            fig_d, ax_d = plt.subplots(figsize=(3, 2.4))
            bars = ax_d.bar(
                ["Positive", "Neutral", "Negative"],
                [counts.get("Positive", 0), counts.get("Neutral", 0), counts.get("Negative", 0)],
                color=["#00c853", "#3d6080", "#d50000"], width=0.45, edgecolor="none"
            )
            for bar, val in zip(bars, [counts.get("Positive", 0), counts.get("Neutral", 0), counts.get("Negative", 0)]):
                if val > 0:
                    ax_d.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
                              str(int(val)), ha="center", va="bottom", fontsize=7, color="#cde4ff")
            ax_d.set_title(f"{row['Symbol']} NEWS SENTIMENT SPLIT")
            ax_d.set_ylim(0, max(counts.max() + 2, 4))
            fig_d.tight_layout()
            col.pyplot(fig_d, clear_figure=True)

    # ════════ COMPARISON TABLE ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">03</div><div class="sec-ttl">SIGNAL COMPARISON TABLE</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

    table_data = []
    for row in summary_rows:
        table_data.append({
            "Symbol": row["Symbol"],
            "Score": f"{row['Score']:+.4f}",
            "Action": row["Action"],
            "Positive Articles": row.get("Positive", 0),
            "Negative Articles": row.get("Negative", 0),
        })

    if table_data:
        df_table = pd.DataFrame(table_data)
        st.dataframe(df_table, use_container_width=True, hide_index=True)
        csv_all = df_table.to_csv(index=False)
        st.download_button("⬇  Export Signal Table CSV", csv_all, "nexus_signals.csv", "text/csv", key="sig_export")

    # ════════ SCORE VISUALISATION — Interactive Plotly ════════
    st.markdown('<div class="sec-hdr" style="margin-top:1.5rem;"><div class="sec-num">04</div><div class="sec-ttl">SCORE VISUALISATION</div><div class="sec-ln"></div></div>', unsafe_allow_html=True)

    syms   = [r["Symbol"] for r in summary_rows]
    scores = [r["Score"]  for r in summary_rows]
    bar_colors = ["#00ff88" if s > 0.1 else ("#ff1744" if s < -0.1 else "#ffab00") for s in scores]
    actions    = [r["Action"] for r in summary_rows]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=syms,
        y=scores,
        marker_color=bar_colors,
        marker_opacity=0.88,
        text=[f"{s:+.4f}" for s in scores],
        textposition="outside",
        textfont=dict(color="#cde4ff", size=12, family="JetBrains Mono"),
        customdata=list(zip(actions, scores)),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Score: <b>%{y:+.4f}</b><br>"
            "Signal: <b>%{customdata[0]}</b>"
            "<extra></extra>"
        ),
        width=0.4,
    ))

    # BUY / SELL threshold lines
    fig.add_hline(y=0.1,  line=dict(color="#00ff88", width=1.2, dash="dash"),
                  annotation_text="BUY +0.10",  annotation_position="top right",
                  annotation_font=dict(color="#00ff88", size=10, family="JetBrains Mono"))
    fig.add_hline(y=-0.1, line=dict(color="#ff1744", width=1.2, dash="dash"),
                  annotation_text="SELL -0.10", annotation_position="bottom right",
                  annotation_font=dict(color="#ff1744", size=10, family="JetBrains Mono"))
    fig.add_hline(y=0, line=dict(color="#3d6080", width=0.6))

    fig.update_layout(
        title=dict(
            text="COMPOSITE SENTIMENT SCORE BY SYMBOL",
            font=dict(color="#cde4ff", size=12, family="JetBrains Mono"),
        ),
        paper_bgcolor="#060d1a",
        plot_bgcolor="#060d1a",
        font=dict(color="#3d6080", family="JetBrains Mono"),
        xaxis=dict(gridcolor="#0e2040", tickfont=dict(color="#cde4ff", size=12)),
        yaxis=dict(
            gridcolor="#0e2040", range=[-1, 1],
            tickfont=dict(color="#3d6080"),
            title=dict(text="Score", font=dict(color="#3d6080")),
            zeroline=False,
        ),
        hoverlabel=dict(
            bgcolor="#0b1929", bordercolor="#1a3560",
            font=dict(color="#cde4ff", family="JetBrains Mono", size=12)
        ),
        hovermode="x unified",
        height=380,
        margin=dict(l=10, r=10, t=50, b=20),
        showlegend=False,
    )

    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    render_sticky_bar(summary_rows)
