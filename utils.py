import sqlite3
import math
import os
import pytz
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import streamlit as st
import yfinance as yf
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
_vader = SentimentIntensityAnalyzer()
import requests
from bs4 import BeautifulSoup
from newsapi import NewsApiClient

IST = pytz.timezone('Asia/Kolkata')
DB_FILE = "nexus_dashboard.db"
COLORS = ["#00f5ff","#7c4dff","#00ff88","#ffab00","#ff1744"]

# ── MATPLOTLIB THEME ──
import matplotlib.pyplot as plt
plt.rcParams.update({
    "figure.facecolor":"#0b1929","axes.facecolor":"#060d1a","axes.edgecolor":"#0e2040",
    "axes.labelcolor":"#3d6080","axes.titlecolor":"#cde4ff","axes.titlesize":8,
    "axes.titleweight":"bold","axes.labelsize":6.5,"axes.grid":True,
    "grid.color":"#0e2040","grid.linewidth":0.5,"xtick.color":"#3d6080","ytick.color":"#3d6080",
    "xtick.labelsize":6,"ytick.labelsize":6,"legend.facecolor":"#0b1929","legend.edgecolor":"#0e2040",
    "legend.fontsize":6.5,"legend.labelcolor":"#cde4ff","lines.linewidth":2,
    "text.color":"#cde4ff","font.family":"monospace","figure.autolayout":True,
})

# ── DATABASE ──
def get_db():
    conn = sqlite3.connect(DB_FILE); conn.row_factory = sqlite3.Row; return conn

def init_db():
    conn = get_db(); c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS sentiment_history (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, date TEXT, time TEXT, score REAL, run_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS news_cache (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, title TEXT, source TEXT, polarity REAL, fetched_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS reddit_cache (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, title TEXT, subreddit TEXT, upvotes INTEGER, polarity REAL, fetched_at TEXT)")
    conn.commit(); conn.close()

init_db()

def record_sentiment(symbol, score):
    now = datetime.now(IST); conn = get_db()
    conn.execute("INSERT INTO sentiment_history (symbol,date,time,score,run_at) VALUES (?,?,?,?,?)",
        (symbol, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), round(score,4), now.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()

def load_history(symbol):
    conn = get_db()
    rows = conn.execute("SELECT date,time,score,run_at FROM sentiment_history WHERE symbol=? ORDER BY run_at ASC LIMIT 500",(symbol,)).fetchall()
    conn.close(); return [dict(r) for r in rows]

def save_news_to_db(symbol, articles_data):
    fa = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S"); conn = get_db()
    conn.execute("DELETE FROM news_cache WHERE symbol=?",(symbol,))
    for a in articles_data:
        conn.execute("INSERT INTO news_cache (symbol,title,source,polarity,fetched_at) VALUES (?,?,?,?,?)",
            (symbol, a["title"], a.get("label",""), a["polarity"], fa))
    conn.commit(); conn.close()

def save_reddit_to_db(symbol, posts, scores):
    fa = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S"); conn = get_db()
    conn.execute("DELETE FROM reddit_cache WHERE symbol=?",(symbol,))
    for p,score in zip(posts,scores):
        conn.execute("INSERT INTO reddit_cache (symbol,title,subreddit,upvotes,polarity,fetched_at) VALUES (?,?,?,?,?,?)",
            (symbol, p["title"], p["subreddit"], p["score"], score, fa))
    conn.commit(); conn.close()

def load_news_from_db(symbol):
    conn = get_db()
    rows = conn.execute("SELECT title,source,polarity,fetched_at FROM news_cache WHERE symbol=? ORDER BY fetched_at DESC",(symbol,)).fetchall()
    conn.close(); return [dict(r) for r in rows]

def load_reddit_from_db(symbol):
    conn = get_db()
    rows = conn.execute("SELECT title,subreddit,upvotes,polarity,fetched_at FROM reddit_cache WHERE symbol=? ORDER BY fetched_at DESC",(symbol,)).fetchall()
    conn.close(); return [dict(r) for r in rows]

def clear_history(symbol=None):
    conn = get_db()
    if symbol:
        conn.execute("DELETE FROM sentiment_history WHERE symbol=?", (symbol,))
    else:
        conn.execute("DELETE FROM sentiment_history")
    conn.commit(); conn.close()

# ── FETCHERS ──
@st.cache_data(ttl=60, show_spinner=False)
def fetch_stock_data(symbol, period):
    return yf.download(symbol, period=period, auto_adjust=True)

@st.cache_data(ttl=30, show_spinner=False)
def get_live_price(symbol):
    try:
        info = yf.Ticker(symbol).fast_info
        live = float(info["last_price"])
        prev = float(info["previous_close"])
        change = live - prev
        pct = (change / prev) * 100
        return {"price": live, "prev_close": prev, "change": change, "pct": pct, "live": True}
    except:
        return None

@st.cache_data(ttl=60, show_spinner=False)
def get_currency_symbol(symbol):
    try:
        info = yf.Ticker(symbol).info
        currency = info.get("currency", "USD")
        symbols = {"USD":"$","INR":"₹","EUR":"€","GBP":"£","JPY":"¥","CNY":"¥","HKD":"HK$","AUD":"A$","CAD":"C$"}
        return symbols.get(currency, currency + " ")
    except:
        return "$"

@st.cache_data(ttl=300, show_spinner=False)
def fetch_news(symbol):
    try:
        api_key = st.secrets.get("NEWSAPI_KEY", os.environ.get("NEWSAPI_KEY"))
        if not api_key:
            return [], "NEWSAPI_KEY not configured (set it in .streamlit/secrets.toml or as an env var)"
        newsapi = NewsApiClient(api_key=api_key)
        news = newsapi.get_everything(q=f"{symbol} stock", language="en", sort_by="publishedAt", page_size=10)
        return news["articles"], None
    except Exception as e:
        return [], str(e)

@st.cache_data(ttl=300, show_spinner=False)
def fetch_google_news(symbol):
    try:
        url = f"https://news.google.com/rss/search?q={symbol}+stock"
        resp = requests.get(url, timeout=5)
        soup = BeautifulSoup(resp.content, features="xml")
        items = soup.find_all("item")[:10]
        return [{"title":i.title.text,"description":i.description.text if i.description else "","publishedAt":i.pubDate.text if i.pubDate else None} for i in items], None
    except Exception as e:
        return [], str(e)

@st.cache_data(ttl=300, show_spinner=False)
def fetch_reddit(symbol):
    """
    Backed by the StockTwits public API instead of Reddit's search.json endpoint.
    Reddit's endpoint now reliably 403s from hosted/cloud IPs (Streamlit Cloud included),
    regardless of User-Agent, so this swaps the data source while keeping the exact same
    return shape: (posts, error) where each post has title/body/score/num_comments/
    created_utc/subreddit — matching what compute_reddit_sentiment() and
    save_reddit_to_db() already expect.
    """
    try:
        url = f"https://api.stocktwits.com/api/2/streams/symbol/{symbol}.json"
        resp = requests.get(url, headers={"User-Agent": "NexusDashboard/1.0"}, timeout=5)
        if resp.status_code != 200:
            return [], f"StockTwits returned status {resp.status_code}"

        messages = resp.json().get("messages", [])
        posts = []
        for m in messages:
            created_utc = None
            created_at = m.get("created_at")
            if created_at:
                try:
                    dt = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                    created_utc = dt.timestamp()
                except Exception:
                    created_utc = None

            posts.append({
                "title": m.get("body", "") or "",
                "body": "",
                "score": (m.get("likes") or {}).get("total", 0),
                "num_comments": 0,
                "created_utc": created_utc,
                "subreddit": "stocktwits",
            })
        return posts, None
    except Exception as e:
        return [], str(e)

def _parse_published(pub_str):
    """
    Parse a published date into a timezone-aware UTC datetime, or None if it cannot be parsed.
    Handles ISO 8601 (NewsAPI, e.g. 2026-12-13T10:00:00Z) and RFC 822 (Google News RSS,
    e.g. Sun, 13 Dec 2026 10:00:00 GMT). A date with no timezone is treated as UTC.
    """
    if not pub_str:
        return None
    text = str(pub_str).strip()
    iso_text = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        dt = datetime.fromisoformat(iso_text)
    except ValueError:
        try:
            dt = parsedate_to_datetime(text)
        except (TypeError, ValueError, IndexError):
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def compute_weighted_sentiment(articles):
    sentiments, weights, labels, article_data = [], [], [], []
    seen = set(); now = datetime.now(timezone.utc)
    for article in articles:
        title = article.get("title","") if isinstance(article,dict) else article.title.text
        if not title or title in seen: continue
        seen.add(title)
        content = title+" "+str(article.get("description","") or "") if isinstance(article,dict) else title
        polarity = _vader.polarity_scores(content)["compound"]
        pub_date = _parse_published(article.get("publishedAt") if isinstance(article,dict) else None)
        weight = 1.0
        if pub_date:
            hours_old = max((now-pub_date).total_seconds()/3600, 0)
            weight = max(0.5**(hours_old/24), 0.1)
        sentiments.append(polarity); weights.append(weight)
        label = "Positive" if polarity>0.05 else ("Negative" if polarity<-0.05 else "Neutral")
        labels.append(label)
        article_data.append({"title":title,"polarity":polarity,"weight":weight,"label":label})
    total_weight = sum(weights)
    weighted_avg = sum(s*w for s,w in zip(sentiments,weights))/total_weight if total_weight else 0
    return weighted_avg, labels, article_data

def compute_reddit_sentiment(posts):
    scores, positive, negative, neutral = [], 0, 0, 0
    now = datetime.now(timezone.utc)
    for p in posts:
        text = p["title"]+" "+p["body"]; polarity = _vader.polarity_scores(text)["compound"]
        weight = 1.0
        if p["created_utc"]:
            try:
                pub = datetime.fromtimestamp(p["created_utc"], tz=timezone.utc)
                hours_old = max((now-pub).total_seconds()/3600, 0)
                weight = max(0.5**(hours_old/24), 0.1)
            except (TypeError, ValueError, OverflowError, OSError):
                weight = 1.0
        weight *= 1 + math.log1p(max(p["score"],0))/10
        if polarity > 0.05: positive += 1
        elif polarity < -0.05: negative += 1
        else: neutral += 1
        scores.append(polarity*weight)
    avg = sum(scores)/len(scores) if scores else 0
    return avg, positive, negative, neutral, len(posts)

def render_sticky_bar(summary_rows):
    if not summary_rows: return
    parts = []
    for row in summary_rows:
        sc = row["Score"]; action = row["Action"]
        sc_color = "#00ff88" if action=="BUY" else ("#ff1744" if action=="SELL" else "#ffab00")
        score_str = f"{sc:+.2f}"
        parts.append(
            f"<div class='sticky-item'>"
            f"<div><div class='sticky-sym'>{row['Symbol']}</div>"
            f"<div style='font-family:monospace;font-size:0.42rem;color:#3d6080;letter-spacing:0.15em;'>SIGNAL</div></div>"
            f"<div class='sticky-score' style='color:{sc_color};'>{score_str}</div>"
            f"<div class='sticky-pill {action}'>{action}</div>"
            f"</div>"
        )
    html = (
        "<div class='sticky-bar'>"
        "<div style='font-family:monospace;font-size:0.44rem;color:#3d6080;letter-spacing:0.2em;white-space:nowrap;'>LIVE SIGNALS</div>"
        + "".join(parts) + "</div>"
    )
    import streamlit as st
    st.markdown(html, unsafe_allow_html=True)

def skeleton_cards(n=3):
    import streamlit as st
    cols = st.columns(n)
    for col in cols:
        col.markdown('<div class="skeleton skeleton-card"></div>', unsafe_allow_html=True)

def skeleton_chart():
    import streamlit as st
    st.markdown('<div class="skeleton skeleton-chart"></div>', unsafe_allow_html=True)

def skeleton_lines(n=5):
    import streamlit as st
    for i in range(n):
        cls = "short" if i % 2 == 1 else ""
        st.markdown(f'<div class="skeleton skeleton-line {cls}" style="margin-bottom:8px;"></div>', unsafe_allow_html=True)