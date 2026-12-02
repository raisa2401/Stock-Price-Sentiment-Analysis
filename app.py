import streamlit as st
from datetime import datetime
import pytz
import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

IST = pytz.timezone('Asia/Kolkata')

st.set_page_config(
    page_title="NEXUS · Stock Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=60 * 1000, key="autorefresh")
except ImportError:
    pass

# ── SHARED CSS ──
SHARED_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700;900&family=Rajdhani:wght@300;400;500;600;700&family=JetBrains+Mono:wght@300;400;600&display=swap');
:root {
    --bg0:#03070f; --bg1:#060d1a; --bg2:#091525; --card:#0b1929;
    --border:#0e2040; --border2:#1a3560;
    --cyan:#00f5ff; --cyan2:#00b8d4;
    --green:#00ff88; --green2:#00c853;
    --red:#ff1744; --red2:#d50000;
    --amber:#ffab00; --purple:#7c4dff;
    --text:#cde4ff; --text2:#7aa3cc; --text3:#3d6080;
    --mono:'JetBrains Mono',monospace;
    --display:'Orbitron',monospace;
    --body:'Rajdhani',sans-serif;
}
html,body,[class*="css"],.stApp {
    background-color:var(--bg0)!important; color:var(--text)!important; font-family:var(--body)!important;
}
.stApp::before {
    content:''; position:fixed; inset:0;
    background-image:linear-gradient(rgba(0,245,255,0.015) 1px,transparent 1px),linear-gradient(90deg,rgba(0,245,255,0.015) 1px,transparent 1px);
    background-size:40px 40px; pointer-events:none; z-index:0;
}

/* ── HIDE MENU/FOOTER ONLY — keep header so toggle arrow works ── */
#MainMenu, footer { visibility:hidden; }

/* ── SIDEBAR COLLAPSE/EXPAND ARROW (top-left when sidebar is closed) ── */
[data-testid="collapsedControl"] {
    visibility:visible!important;
    opacity:1!important;
}
[data-testid="collapsedControl"] svg {
    fill:#00f5ff!important;
    color:#00f5ff!important;
    filter:drop-shadow(0 0 5px rgba(0,245,255,0.6))!important;
}

/* ── SIDEBAR INTERNAL CLOSE BUTTON ── */
[data-testid="stSidebarCollapseButton"] button {
    visibility:visible!important;
    color:#00f5ff!important;
    opacity:1!important;
}
[data-testid="stSidebarCollapseButton"] svg {
    fill:#00f5ff!important;
    filter:drop-shadow(0 0 5px rgba(0,245,255,0.6))!important;
}

/* ── NAV LINKS — target every possible child element ── */
[data-testid="stSidebarNav"] a,
[data-testid="stSidebarNav"] a *,
[data-testid="stSidebarNav"] li a,
[data-testid="stSidebarNav"] li a * {
    color:#cde4ff!important;
    -webkit-text-fill-color:#cde4ff!important;
    font-family:'JetBrains Mono',monospace!important;
    font-weight:700!important;
    font-size:0.85rem!important;
    opacity:1!important;
    text-decoration:none!important;
}
[data-testid="stSidebarNav"] a:hover,
[data-testid="stSidebarNav"] a:hover * {
    color:#00f5ff!important;
    -webkit-text-fill-color:#00f5ff!important;
    background:rgba(0,245,255,0.08)!important;
}
[data-testid="stSidebarNav"] a[aria-current="page"],
[data-testid="stSidebarNav"] a[aria-current="page"] * {
    color:#00f5ff!important;
    -webkit-text-fill-color:#00f5ff!important;
    border-left:2px solid #00f5ff!important;
    background:rgba(0,245,255,0.1)!important;
}

.block-container{padding:1.5rem 2rem 4rem 2rem!important;max-width:100%!important;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#060d1a 0%,#03070f 100%)!important;border-right:1px solid var(--border2)!important;}
.sidebar-logo{font-family:var(--display);font-size:1.7rem;font-weight:900;letter-spacing:0.35em;background:linear-gradient(135deg,var(--cyan),var(--purple));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;padding:1.2rem 0 0.2rem 0;}
.sidebar-sub{font-family:var(--mono);font-size:0.55rem;letter-spacing:0.3em;color:var(--text3);margin-bottom:1rem;}
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(0,255,136,0.07);border:1px solid rgba(0,255,136,0.2);border-radius:20px;padding:3px 10px;font-family:var(--mono);font-size:0.7rem;color:var(--green);letter-spacing:0.12em;}
.live-dot{width:5px;height:5px;background:var(--green);border-radius:50%;box-shadow:0 0 6px var(--green);animation:blink 1.4s ease-in-out infinite;}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0.2}}
.stTextInput>div>div>input,.stTextInput input{background:#0a1f38!important;border:1px solid #1a3560!important;border-radius:6px!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;font-family:'JetBrains Mono',monospace!important;font-size:0.95rem!important;padding:0.45rem 0.75rem!important;caret-color:#00f5ff!important;}
.stTextInput input:focus{border-color:#00f5ff!important;box-shadow:0 0 0 2px rgba(0,245,255,0.15)!important;}
.stTextInput input::placeholder{color:#3d6080!important;-webkit-text-fill-color:#3d6080!important;}
.stTextInput label,.stSelectbox label{font-family:'JetBrains Mono',monospace!important;font-size:0.75rem!important;letter-spacing:0.2em!important;color:#00f5ff!important;-webkit-text-fill-color:#00f5ff!important;text-transform:uppercase!important;}
.stSelectbox>div>div{background:#0a1f38!important;border:1px solid #1a3560!important;border-radius:6px!important;}
.stSelectbox span{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;font-family:'JetBrains Mono',monospace!important;}
.price-card{background:var(--card);border:1px solid var(--border2);border-radius:10px;padding:1.2rem 1.4rem;position:relative;overflow:hidden;transition:all 0.2s;}
.price-card::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,var(--cyan),var(--purple));}
.price-card.up::before{background:linear-gradient(90deg,var(--green),var(--cyan));}
.price-card.down::before{background:linear-gradient(90deg,var(--red),var(--purple));}
.price-card:hover{border-color:var(--cyan2);box-shadow:0 0 20px rgba(0,245,255,0.07);transform:translateY(-1px);}
.pc-sym{font-family:var(--display);font-size:0.75rem;letter-spacing:0.3em;color:var(--text3);margin-bottom:4px;}
.pc-price{font-family:var(--display);font-size:2.2rem;font-weight:700;color:var(--text);line-height:1;}
.pc-chg{font-family:var(--mono);font-size:0.9rem;margin-top:6px;font-weight:600;}
.pc-chg.up{color:var(--green);}.pc-chg.down{color:var(--red);}
.pc-lbl{font-family:var(--mono);font-size:0.65rem;color:var(--text3);letter-spacing:0.15em;margin-top:2px;}
.chart-card{background:var(--card);border:1px solid var(--border2);border-radius:10px;padding:1rem;overflow:hidden;}
.signal-card{background:var(--card);border:1px solid var(--border2);border-radius:10px;padding:1.4rem;text-align:center;}
.signal-card.buy{border-color:rgba(0,255,136,0.3);box-shadow:0 0 25px rgba(0,255,136,0.05);}
.signal-card.sell{border-color:rgba(255,23,68,0.3);box-shadow:0 0 25px rgba(255,23,68,0.05);}
.signal-card.hold{border-color:rgba(255,171,0,0.3);box-shadow:0 0 25px rgba(255,171,0,0.05);}
.signal-sym{font-family:var(--display);font-size:0.8rem;letter-spacing:0.3em;color:var(--text3);margin-bottom:6px;}
.signal-score{font-family:var(--display);font-size:2.8rem;font-weight:700;line-height:1;}
.action-pill{font-family:var(--display);font-size:1rem;letter-spacing:0.3em;font-weight:600;margin-top:8px;padding:4px 16px;border-radius:30px;display:inline-block;}
.action-pill.BUY{background:rgba(0,255,136,0.1);color:var(--green);border:1px solid var(--green2);}
.action-pill.SELL{background:rgba(255,23,68,0.1);color:var(--red);border:1px solid var(--red2);}
.action-pill.HOLD{background:rgba(255,171,0,0.1);color:var(--amber);border:1px solid var(--amber);}
.news-card{background:var(--bg2);border:1px solid var(--border);border-left:3px solid var(--border2);border-radius:6px;padding:0.65rem 1rem;margin-bottom:0.42rem;transition:all 0.15s;}
.news-card:hover{background:var(--card);}
.news-card.pos{border-left-color:var(--green2);}.news-card.neg{border-left-color:var(--red2);}.news-card.neu{border-left-color:var(--text3);}
.news-title{font-size:0.95rem;color:var(--text);line-height:1.45;font-weight:500;}
.news-meta{font-family:var(--mono);font-size:0.72rem;color:var(--text3);margin-top:4px;display:flex;gap:10px;align-items:center;}
.badge{font-family:var(--mono);font-size:0.7rem;padding:1px 7px;border-radius:3px;font-weight:600;letter-spacing:0.08em;}
.badge.pos{background:rgba(0,200,83,0.12);color:var(--green);border:1px solid rgba(0,200,83,0.25);}
.badge.neg{background:rgba(213,0,0,0.12);color:var(--red);border:1px solid rgba(213,0,0,0.25);}
.badge.neu{background:rgba(61,96,128,0.25);color:var(--text3);border:1px solid rgba(61,96,128,0.35);}
.reddit-card{background:var(--bg2);border:1px solid var(--border);border-left:3px solid #ff4500;border-radius:6px;padding:0.6rem 0.9rem;margin-bottom:0.38rem;transition:all 0.15s;}
.reddit-card:hover{background:var(--card);}
.reddit-title{font-size:0.95rem;color:var(--text);line-height:1.4;}
.reddit-meta{font-family:var(--mono);font-size:0.72rem;color:var(--text3);margin-top:3px;}
.mini-stat{background:var(--bg2);border:1px solid var(--border);border-radius:6px;padding:0.5rem 0.6rem;text-align:center;}
.mini-val{font-family:var(--display);font-size:1.6rem;font-weight:700;line-height:1.1;}
.mini-lbl{font-family:var(--mono);font-size:0.68rem;letter-spacing:0.15em;color:var(--text3);margin-top:2px;}
.combined-bar{background:var(--card);border:1px solid var(--border2);border-radius:10px;padding:1.2rem 1.8rem;display:flex;align-items:center;justify-content:space-between;margin-top:1rem;}
.cb-lbl{font-family:var(--mono);font-size:0.75rem;letter-spacing:0.2em;color:var(--text3);}
.cb-score{font-family:var(--display);font-size:3rem;font-weight:700;line-height:1.1;margin-top:2px;}
.cb-src{font-family:var(--mono);font-size:0.7rem;color:var(--text3);margin-top:4px;}
.sec-hdr{display:flex;align-items:center;gap:10px;margin-bottom:1rem;margin-top:1.5rem;}
.sec-num{font-family:var(--display);font-size:0.7rem;color:var(--cyan);letter-spacing:0.3em;opacity:0.6;}
.sec-ttl{font-family:var(--display);font-size:1.05rem;letter-spacing:0.25em;color:var(--text);font-weight:600;}
.sec-ln{flex:1;height:1px;background:linear-gradient(90deg,var(--border2),transparent);}
.page-title{font-family:var(--display);font-size:1.6rem;font-weight:700;letter-spacing:0.2em;color:var(--text);margin-bottom:0.25rem;}
.page-subtitle{font-family:var(--mono);font-size:0.65rem;letter-spacing:0.3em;color:var(--text3);margin-bottom:1.5rem;}
@keyframes shimmer{0%{background-position:-800px 0}100%{background-position:800px 0}}
.skeleton{background:linear-gradient(90deg,#0b1929 25%,#1a3560 50%,#0b1929 75%);background-size:800px 100%;animation:shimmer 1.5s infinite;border-radius:6px;}
.skeleton-card{height:110px;border-radius:10px;margin-bottom:0.5rem;}
.skeleton-line{height:14px;margin-bottom:8px;border-radius:4px;}
.skeleton-line.short{width:60%;}
.skeleton-chart{height:220px;border-radius:10px;}
.stDownloadButton>button{background:rgba(0,245,255,0.08)!important;border:1px solid var(--cyan2)!important;color:var(--cyan)!important;font-family:var(--mono)!important;font-size:0.75rem!important;letter-spacing:0.2em!important;border-radius:6px!important;padding:0.4rem 1rem!important;}
.stDownloadButton>button:hover{background:rgba(0,245,255,0.15)!important;box-shadow:0 0 12px rgba(0,245,255,0.2)!important;}
.stButton>button{background:#0a1f38!important;border:1px solid #1a3560!important;border-radius:6px!important;color:#cde4ff!important;-webkit-text-fill-color:#cde4ff!important;}
.stButton>button:hover{border-color:#00f5ff!important;box-shadow:0 0 10px rgba(0,245,255,0.15)!important;color:#00f5ff!important;-webkit-text-fill-color:#00f5ff!important;}
.stAlert,div[data-testid="stAlert"]{background:#0a1f38!important;border:1px solid #1a3560!important;border-radius:6px!important;}
div[data-testid="stAlert"] p,div[data-testid="stAlert"] span{color:#cde4ff!important;-webkit-text-fill-color:#cde4ff!important;font-family:'JetBrains Mono',monospace!important;font-size:0.72rem!important;}
/* fix radio/selectbox text back to light */
.stRadio label span, .stRadio div[data-testid="stMarkdownContainer"] p,
[data-baseweb="select"] [data-testid="stMarkdownContainer"] p,
.stSelectbox label, .stSelectbox span[data-testid="stText"] {
    color:#cde4ff!important;-webkit-text-fill-color:#cde4ff!important;
}
.disclaimer{background:rgba(255,171,0,0.04);border:1px solid rgba(255,171,0,0.15);border-left:3px solid var(--amber);border-radius:6px;padding:0.9rem 1.2rem;font-size:0.95rem;color:var(--text3);line-height:1.7;margin-top:1.5rem;}
.sticky-bar{position:fixed;bottom:0;left:0;right:0;z-index:9999;background:rgba(6,13,26,0.96);border-top:1px solid #1a3560;backdrop-filter:blur(12px);padding:0.55rem 2.5rem;display:flex;align-items:center;justify-content:space-between;gap:1rem;}
.sticky-bar::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,var(--cyan),var(--purple),var(--green),transparent);opacity:0.5;}
.sticky-item{display:flex;align-items:center;gap:10px;flex:1;justify-content:center;border-right:1px solid #0e2040;padding-right:1rem;}
.sticky-item:last-child{border-right:none;}
.sticky-sym{font-family:var(--display);font-size:0.78rem;letter-spacing:0.2em;color:var(--text3);}
.sticky-score{font-family:var(--display);font-size:1.2rem;font-weight:700;}
.sticky-pill{font-family:var(--display);font-size:0.78rem;font-weight:700;letter-spacing:0.18em;padding:3px 10px;border-radius:20px;}
.sticky-pill.BUY{background:rgba(0,255,136,0.12);color:#00ff88;border:1px solid #00c853;}
.sticky-pill.SELL{background:rgba(255,23,68,0.12);color:#ff1744;border:1px solid #d50000;}
.sticky-pill.HOLD{background:rgba(255,171,0,0.12);color:#ffab00;border:1px solid #ffab00;}
::-webkit-scrollbar{width:4px;height:4px;}
::-webkit-scrollbar-track{background:var(--bg0);}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:4px;}
div[data-testid="stSpinner"]>div{border-top-color:var(--cyan)!important;}
.streamlit-expanderHeader{background:var(--card)!important;border:1px solid var(--border2)!important;border-radius:6px!important;color:var(--text2)!important;font-family:var(--mono)!important;font-size:0.65rem!important;}
.streamlit-expanderContent{background:var(--bg1)!important;border:1px solid var(--border)!important;}
.block-container{padding-bottom:80px!important;}
</style>
"""

# ── Inject CSS at the very top, before navigation renders ──
st.markdown(SHARED_CSS, unsafe_allow_html=True)


# ── SIDEBAR ──
def render_sidebar():
    st.markdown(SHARED_CSS, unsafe_allow_html=True)
    with st.sidebar:
        now_ist = datetime.now(IST)
        st.markdown(f"""
        <div class="sidebar-logo">NEXUS</div>
        <div class="sidebar-sub">STOCK INTELLIGENCE PLATFORM</div>
        <div class="live-badge"><div class="live-dot"></div>LIVE · 60s</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;color:#3d6080;margin-top:5px;">
            IST {now_ist.strftime('%H:%M:%S')}
        </div>
        <hr style="border-color:#1a3560;margin:1rem 0 0.5rem 0;">
        """, unsafe_allow_html=True)

        st.markdown('<p style="font-family:\'JetBrains Mono\',monospace;font-size:0.6rem;letter-spacing:0.3em;color:#3d6080;">WATCHLIST</p>', unsafe_allow_html=True)
        raw_input = st.text_input("SYMBOL(S)", st.session_state.get("symbols_input", "AAPL"), placeholder="AAPL, MSFT ...")
        st.session_state["symbols_input"] = raw_input

        period_options = {"1M":"1mo","3M":"3mo","6M":"6mo","1Y":"1y","2Y":"2y"}
        if "selected_period_label" not in st.session_state:
            st.session_state["selected_period_label"] = "6M"
        selected_period_label = st.session_state["selected_period_label"]
        selected_period = period_options[selected_period_label]

        st.markdown('<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.6rem;letter-spacing:0.3em;color:#3d6080;margin-bottom:5px;">PERIOD</div>', unsafe_allow_html=True)
        pcols = st.columns(len(period_options))
        for i, label in enumerate(period_options.keys()):
            with pcols[i]:
                if label == selected_period_label:
                    st.markdown(f"""
                    <div style="background:rgba(0,245,255,0.12);border:1px solid #00f5ff;border-radius:5px;
                        padding:4px 2px;text-align:center;font-family:'JetBrains Mono',monospace;
                        font-size:0.7rem;color:#00f5ff;-webkit-text-fill-color:#00f5ff;
                        font-weight:700;box-shadow:0 0 6px rgba(0,245,255,0.2);">{label}</div>
                    """, unsafe_allow_html=True)
                else:
                    if st.button(label, key=f"per_{label}"):
                        st.session_state["selected_period_label"] = label
                        st.rerun()

        st.markdown("""
        <hr style="border-color:#1a3560;margin:0.8rem 0;">
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.58rem;color:#3d6080;line-height:2.2;">
            <span style="color:#00ff88;">▲ BUY</span> score &gt; +0.10<br>
            <span style="color:#ffab00;">◆ HOLD</span> ±0.10<br>
            <span style="color:#ff1744;">▼ SELL</span> score &lt; -0.10
        </div>""", unsafe_allow_html=True)

    stock_symbols = [s.strip().upper() for s in raw_input.split(",") if s.strip()]
    if len(stock_symbols) > 5:
        stock_symbols = stock_symbols[:5]
    st.session_state["stock_symbols"] = stock_symbols
    st.session_state["selected_period"] = selected_period
    st.session_state["selected_period_label"] = selected_period_label
    return stock_symbols, selected_period, selected_period_label


# ══════════════════════════════════════════════
# PAGE FUNCTIONS
# ══════════════════════════════════════════════

def page_market_data():
    from page_modules.market_data import render
    stock_symbols, selected_period, selected_period_label = render_sidebar()
    if not stock_symbols:
        st.error("Enter at least one symbol."); return
    render(stock_symbols, selected_period, selected_period_label)

def page_sentiment():
    from page_modules.sentiment import render
    stock_symbols, _, _ = render_sidebar()
    if not stock_symbols:
        st.error("Enter at least one symbol."); return
    render(stock_symbols)

def page_signals():
    from page_modules.signals import render
    stock_symbols, _, _ = render_sidebar()
    render(stock_symbols)

def page_history():
    from page_modules.history import render
    stock_symbols, _, _ = render_sidebar()
    if not stock_symbols:
        st.error("Enter at least one symbol."); return
    render(stock_symbols)



# ── NAVIGATION ──
pg = st.navigation([
    st.Page(page_market_data,  title="Market Data",  icon="📈", default=True),
    st.Page(page_sentiment,    title="Sentiment",    icon="🧠"),
    st.Page(page_signals,      title="Signals",      icon="🚦"),
    st.Page(page_history,      title="History",      icon="🕐"),
])

pg.run()
