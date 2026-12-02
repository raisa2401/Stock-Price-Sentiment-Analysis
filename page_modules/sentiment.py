import streamlit as st
import pandas as pd
from utils import (
    fetch_news, fetch_google_news, fetch_reddit,
    compute_weighted_sentiment, compute_reddit_sentiment,
    save_news_to_db, save_reddit_to_db, record_sentiment,
    COLORS, skeleton_lines, render_sticky_bar
)
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
_vader = SentimentIntensityAnalyzer()


def render(stock_symbols):
    st.markdown("""
    <div class="page-title">SENTIMENT INTELLIGENCE</div>
    <div class="page-subtitle">NEWS FLOW · REDDIT SOCIAL PULSE · COMPOSITE SIGNALS</div>
    """, unsafe_allow_html=True)

    summary_rows = []

    for sym_idx, sym in enumerate(stock_symbols):
        color = COLORS[sym_idx % len(COLORS)]
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;margin:1.8rem 0 1rem 0;">
            <div style="width:3px;height:24px;background:{color};border-radius:2px;box-shadow:0 0 10px {color};"></div>
            <div style="font-family:'Orbitron',monospace;font-size:0.85rem;font-weight:700;color:{color};letter-spacing:0.35em;">{sym}</div>
            <div style="flex:1;height:1px;background:linear-gradient(90deg,{color}55,transparent);"></div>
        </div>""", unsafe_allow_html=True)

        n_col, r_col = st.columns(2)

        # ── NEWS ──
        with n_col:
            st.markdown("""
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;letter-spacing:0.28em;
                color:#3d6080;margin-bottom:0.7rem;text-transform:uppercase;">
                ◈ Newsflow Analysis
            </div>""", unsafe_allow_html=True)

            news_avg = 0.0
            news_labels = []
            article_data_out = []

            news_placeholder = st.empty()
            with news_placeholder.container():
                skeleton_lines(5)

            with st.spinner("Fetching news..."):
                articles, err = fetch_news(sym)
                google_err = None
                if not articles:
                    articles, google_err = fetch_google_news(sym)

            news_placeholder.empty()

            if not articles:
                st.warning(f"No news found for {sym}.")
                # Surface the real reason instead of swallowing it, so failures
                # (missing NEWSAPI_KEY, rate limits, fetch errors) are visible.
                if err:
                    st.caption(f"NewsAPI: {err}")
                if google_err:
                    st.caption(f"Google News fallback: {google_err}")
            else:
                news_avg, news_labels, article_data = compute_weighted_sentiment(articles)
                save_news_to_db(sym, article_data)
                article_data_out = article_data

                for a in article_data[:8]:
                    cls = "pos" if a["label"] == "Positive" else ("neg" if a["label"] == "Negative" else "neu")
                    st.markdown(f"""
                    <div class="news-card {cls}">
                        <div class="news-title">{a['title'][:115]}{'...' if len(a['title'])>115 else ''}</div>
                        <div class="news-meta">
                            <span class="badge {cls}">{a['label'].upper()}</span>
                            <span>{a['polarity']:+.3f}</span>
                            <span>wt {a['weight']:.2f}×</span>
                        </div>
                    </div>""", unsafe_allow_html=True)

                st.markdown(
                    f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.62rem;color:#3d6080;margin-top:6px;">'
                    f'AVG SCORE <span style="color:#cde4ff;font-weight:600;">{news_avg:+.4f}</span>'
                    f'&nbsp;&nbsp;({len(article_data)} articles)</div>',
                    unsafe_allow_html=True
                )

                # export news csv
                if article_data:
                    csv = pd.DataFrame(article_data).to_csv(index=False)
                    st.download_button(f"⬇  {sym} News CSV", csv, f"{sym}_news.csv", "text/csv", key=f"news_csv_{sym}")

        # ── REDDIT ──
        with r_col:
            st.markdown("""
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;letter-spacing:0.28em;
                color:#3d6080;margin-bottom:0.7rem;text-transform:uppercase;">
                ◈ Social Pulse · Reddit
            </div>""", unsafe_allow_html=True)

            rd_avg = 0.0
            positive_count = negative_count = neutral_count = 0

            reddit_placeholder = st.empty()
            with reddit_placeholder.container():
                skeleton_lines(5)

            with st.spinner("Fetching Reddit..."):
                posts, reddit_err = fetch_reddit(sym)

            reddit_placeholder.empty()

            if not posts:
                st.warning(f"No Reddit posts found for {sym}.")
                # Surface the real reason (StockTwits status code / exception) instead
                # of a generic empty-state message.
                if reddit_err:
                    st.caption(f"StockTwits: {reddit_err}")
            else:
                rd_avg, positive_count, negative_count, neutral_count, total = compute_reddit_sentiment(posts)
                reddit_polarities = [_vader.polarity_scores(p["title"] + " " + p["body"])["compound"] for p in posts]
                save_reddit_to_db(sym, posts, reddit_polarities)

                m1, m2, m3, m4 = st.columns(4)
                for mc, lbl, val, clr in [
                    (m1, "POSTS", total, "#cde4ff"),
                    (m2, "Positive", positive_count, "#00ff88"),
                    (m3, "Negative", negative_count, "#ff1744"),
                    (m4, "Neutral", neutral_count, "#ffab00")
                ]:
                    mc.markdown(
                        f'<div class="mini-stat"><div class="mini-val" style="color:{clr};">{val}</div>'
                        f'<div class="mini-lbl">{lbl}</div></div>',
                        unsafe_allow_html=True
                    )

                st.markdown("<div style='margin-top:0.6rem;'></div>", unsafe_allow_html=True)

                for p in posts[:7]:
                    polarity = _vader.polarity_scores(p["title"] + " " + p["body"])["compound"]
                    cls = "pos" if polarity > 0.05 else ("neg" if polarity < -0.05 else "neu")
                    st.markdown(f"""
                    <div class="reddit-card">
                        <div class="reddit-title">{p['title'][:110]}{'...' if len(p['title'])>110 else ''}</div>
                        <div class="reddit-meta">r/{p['subreddit']} · ⬆ {p['score']}
                            <span class="badge {cls}">{polarity:+.3f}</span>
                        </div>
                    </div>""", unsafe_allow_html=True)

                st.markdown(
                    f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.62rem;color:#3d6080;margin-top:6px;">'
                    f'AVG SCORE <span style="color:#cde4ff;font-weight:600;">{rd_avg:+.4f}</span>'
                    f'&nbsp;&nbsp;({len(posts)} posts)</div>',
                    unsafe_allow_html=True
                )

                # export reddit csv
                reddit_rows = [{"title": p["title"], "subreddit": p["subreddit"], "score": p["score"],
                                 "polarity": _vader.polarity_scores(p["title"] + " " + p["body"])["compound"]} for p in posts]
                csv_r = pd.DataFrame(reddit_rows).to_csv(index=False)
                st.download_button(f"⬇  {sym} Reddit CSV", csv_r, f"{sym}_reddit.csv", "text/csv", key=f"reddit_csv_{sym}")

        # ── COMBINED SIGNAL ──
        if articles and posts:
            combined = round(0.6 * news_avg + 0.4 * rd_avg, 4); source_note = "60% NEWS · 40% REDDIT"
        elif articles:
            combined = round(news_avg, 4); source_note = "NEWS ONLY"
        elif posts:
            combined = round(rd_avg, 4); source_note = "REDDIT ONLY"
        else:
            combined = 0.0; source_note = "NO DATA"

        action = "BUY" if combined > 0.1 else ("SELL" if combined < -0.1 else "HOLD")
        sc = "#00ff88" if action == "BUY" else ("#ff1744" if action == "SELL" else "#ffab00")

        st.markdown(f"""
        <div class="combined-bar">
            <div>
                <div class="cb-lbl">COMBINED SIGNAL · {source_note}</div>
                <div class="cb-score" style="color:{sc};">{combined:+.4f}</div>
                <div class="cb-src">{sym} · Weighted composite score</div>
            </div>
            <div style="text-align:right;">
                <div class="action-pill {action}">{action}</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.46rem;color:#3d6080;margin-top:8px;letter-spacing:0.15em;">RECOMMENDED SIGNAL</div>
            </div>
        </div>""", unsafe_allow_html=True)

        record_sentiment(sym, combined)
        summary_rows.append({
            "Symbol": sym, "Score": combined, "Action": action,
            "Labels": news_labels, "Positive": positive_count,
            "Negative": negative_count, "Color": color
        })

    # Store for other pages
    st.session_state["summary_rows"] = summary_rows
    render_sticky_bar(summary_rows)

    # ── DISCLAIMER ──
    st.markdown("""
    <div class="disclaimer" style="margin-bottom:70px;">
    ⚠ &nbsp;<strong>DISCLAIMER</strong> — All signals are derived purely from news and social media sentiment analysis.
    This is not financial advice. Sentiment analysis has significant limitations and should never be the sole basis
    for investment decisions. Consult a qualified financial advisor before making any investment decisions.
    </div>""", unsafe_allow_html=True)
