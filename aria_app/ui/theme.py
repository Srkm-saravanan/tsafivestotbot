"""
ARIA UI Theme — Dark aerospace theme CSS.
Injected once in app.py via st.markdown.
"""

THEME_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --bg-primary: #0a0e1a;
    --bg-secondary: #101625;
    --bg-card: #141824;
    --bg-card-hover: #1a2035;
    --bg-input: #0d1220;
    --accent: #00d4ff;
    --accent-glow: rgba(0,212,255,0.3);
    --accent-dim: rgba(0,212,255,0.15);
    --text-primary: #e8ecf4;
    --text-secondary: #8892a8;
    --text-muted: #5a6478;
    --border: rgba(0,212,255,0.12);
    --border-active: rgba(0,212,255,0.4);
    --green: #00e676; --green-bg: rgba(0,230,118,0.12);
    --yellow: #ffab00; --yellow-bg: rgba(255,171,0,0.12);
    --red: #ff1744; --red-bg: rgba(255,23,68,0.12);
    --blue: #448aff; --blue-bg: rgba(68,138,255,0.12);
    --amber: #ff9100; --amber-bg: rgba(255,145,0,0.12);
    --purple: #b388ff; --purple-bg: rgba(179,136,255,0.12);
    --font-mono: 'JetBrains Mono', monospace;
    --font-sans: 'Inter', sans-serif;
    --radius: 12px; --radius-sm: 8px;
    --shadow: 0 4px 24px rgba(0,0,0,0.4);
    --shadow-glow: 0 0 20px rgba(0,212,255,0.15);
}

.stApp { background: var(--bg-primary) !important; color: var(--text-primary) !important; font-family: var(--font-sans) !important; }
.stApp > header { background: transparent !important; }
.main .block-container { padding-top: 2rem !important; max-width: 1200px !important; }

section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0d1220 0%, #0a0e1a 100%) !important; border-right: 1px solid var(--border) !important; }
section[data-testid="stSidebar"] .stMarkdown p, section[data-testid="stSidebar"] label { color: var(--text-secondary) !important; }
section[data-testid="stSidebar"] .stMarkdown h1, section[data-testid="stSidebar"] .stMarkdown h2, section[data-testid="stSidebar"] .stMarkdown h3 { color: var(--accent) !important; }

h1,h2,h3,h4,h5,h6 { font-family: var(--font-sans) !important; color: var(--text-primary) !important; }
h1 { font-weight: 800 !important; background: linear-gradient(135deg, var(--accent), #7c4dff, var(--accent)) !important; background-size: 200% auto !important; -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important; background-clip: text !important; animation: grad 4s ease infinite !important; }
@keyframes grad { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }

.stTabs [data-baseweb="tab-list"] { background: var(--bg-secondary) !important; border-radius: var(--radius) !important; padding: 4px !important; border: 1px solid var(--border) !important; }
.stTabs [data-baseweb="tab"] { color: var(--text-secondary) !important; font-family: var(--font-sans) !important; font-weight: 600 !important; font-size: 0.85rem !important; letter-spacing: 0.05em !important; text-transform: uppercase !important; border-radius: var(--radius-sm) !important; padding: 10px 20px !important; transition: all 0.3s ease !important; }
.stTabs [data-baseweb="tab"]:hover { color: var(--accent) !important; background: var(--accent-dim) !important; }
.stTabs [aria-selected="true"] { color: var(--bg-primary) !important; background: var(--accent) !important; box-shadow: 0 0 16px var(--accent-glow) !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

.stButton > button { background: linear-gradient(135deg, var(--accent), #0099cc) !important; color: var(--bg-primary) !important; border: none !important; border-radius: var(--radius-sm) !important; font-weight: 700 !important; font-size: 0.85rem !important; letter-spacing: 0.08em !important; text-transform: uppercase !important; padding: 10px 24px !important; box-shadow: 0 4px 16px rgba(0,212,255,0.25) !important; transition: all 0.3s ease !important; }
.stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 8px 24px rgba(0,212,255,0.4) !important; }

.stDownloadButton > button { background: linear-gradient(135deg, #1a2035, #141824) !important; color: var(--accent) !important; border: 1px solid var(--border-active) !important; border-radius: var(--radius-sm) !important; font-weight: 600 !important; padding: 10px 24px !important; }
.stDownloadButton > button:hover { background: var(--accent-dim) !important; box-shadow: var(--shadow-glow) !important; }

.stTextInput > div > div > input, .stTextArea > div > div > textarea { background: var(--bg-input) !important; color: var(--text-primary) !important; border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; font-family: var(--font-mono) !important; font-size: 0.9rem !important; }
.stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 2px var(--accent-dim) !important; }

.stSelectbox > div > div { background: var(--bg-input) !important; border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; }
.stTextInput label, .stTextArea label, .stSelectbox label, .stFileUploader label { color: var(--text-secondary) !important; font-weight: 600 !important; font-size: 0.8rem !important; letter-spacing: 0.06em !important; text-transform: uppercase !important; }

[data-testid="stMetricValue"] { color: var(--accent) !important; font-family: var(--font-mono) !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: var(--text-secondary) !important; text-transform: uppercase !important; letter-spacing: 0.05em !important; font-size: 0.75rem !important; }

.stJson { background: var(--bg-card) !important; border: 1px solid var(--border) !important; border-radius: var(--radius) !important; font-family: var(--font-mono) !important; }

.aria-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px 24px; margin-bottom: 16px; box-shadow: var(--shadow); transition: all 0.3s ease; }
.aria-card:hover { border-color: var(--border-active); background: var(--bg-card-hover); box-shadow: var(--shadow), var(--shadow-glow); }

.aria-badge { display: inline-flex; align-items: center; gap: 6px; padding: 4px 12px; border-radius: 20px; font-family: var(--font-mono); font-weight: 600; font-size: 0.75rem; letter-spacing: 0.04em; text-transform: uppercase; }
.aria-badge-green { background: var(--green-bg); color: var(--green); border: 1px solid rgba(0,230,118,0.3); }
.aria-badge-yellow { background: var(--yellow-bg); color: var(--yellow); border: 1px solid rgba(255,171,0,0.3); }
.aria-badge-red { background: var(--red-bg); color: var(--red); border: 1px solid rgba(255,23,68,0.3); }
.aria-badge-blue { background: var(--blue-bg); color: var(--blue); border: 1px solid rgba(68,138,255,0.3); }

.aria-flag { display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 8px; font-family: var(--font-mono); font-weight: 600; font-size: 0.78rem; margin: 4px 4px 4px 0; }
.aria-flag-info { background: var(--blue-bg); color: var(--blue); border: 1px solid rgba(68,138,255,0.3); }
.aria-flag-warning { background: var(--amber-bg); color: var(--amber); border: 1px solid rgba(255,145,0,0.3); }
.aria-flag-critical { background: var(--red-bg); color: var(--red); border: 1px solid rgba(255,23,68,0.3); animation: pulse-crit 2s ease-in-out infinite; }
@keyframes pulse-crit { 0%,100%{box-shadow:0 0 4px rgba(255,23,68,0.2)} 50%{box-shadow:0 0 16px rgba(255,23,68,0.5),0 0 32px rgba(255,23,68,0.2)} }

.aria-stat { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px 20px; text-align: center; transition: all 0.3s ease; }
.aria-stat:hover { border-color: var(--accent); box-shadow: var(--shadow-glow); }
.aria-stat-value { font-family: var(--font-mono); font-weight: 700; font-size: 2rem; color: var(--accent); line-height: 1.2; }
.aria-stat-label { font-family: var(--font-sans); font-weight: 600; font-size: 0.7rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.1em; margin-top: 4px; }

.aria-transcript { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; font-family: var(--font-mono); font-size: 0.88rem; line-height: 1.7; color: var(--text-primary); white-space: pre-wrap; word-wrap: break-word; max-height: 400px; overflow-y: auto; }

.aria-header { text-align: center; padding: 8px 0 24px; }
.aria-logo-text { font-family: var(--font-sans); font-weight: 900; font-size: 2.8rem; letter-spacing: 0.15em; background: linear-gradient(135deg, var(--accent), #7c4dff, #00e676); background-size: 200% auto; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; animation: grad 4s ease infinite; margin: 0; }
.aria-subtitle { font-family: var(--font-sans); font-size: 0.85rem; color: var(--text-muted); letter-spacing: 0.15em; text-transform: uppercase; margin-top: 4px; }

.aria-category { display: inline-block; padding: 3px 10px; border-radius: 4px; font-family: var(--font-mono); font-weight: 600; font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; }
.aria-cat-observation { background: var(--blue-bg); color: var(--blue); }
.aria-cat-measurement { background: var(--green-bg); color: var(--green); }
.aria-cat-anomaly { background: var(--amber-bg); color: var(--amber); }
.aria-cat-safety_alert { background: var(--red-bg); color: var(--red); }
.aria-cat-conclusion { background: var(--purple-bg); color: var(--purple); }

.sidebar-stat-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(0,212,255,0.08); }
.sidebar-stat-label { font-size: 0.78rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.06em; }
.sidebar-stat-value { font-family: var(--font-mono); font-weight: 600; font-size: 0.9rem; color: var(--accent); }

.aria-section-divider { display: flex; align-items: center; gap: 12px; margin: 24px 0 16px; }
.aria-section-divider::before, .aria-section-divider::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, transparent, var(--border), transparent); }
.aria-section-title { font-weight: 700; font-size: 0.8rem; color: var(--text-secondary); letter-spacing: 0.1em; text-transform: uppercase; white-space: nowrap; }

.aria-highlight { background: rgba(0,212,255,0.2); padding: 1px 4px; border-radius: 3px; color: var(--accent); font-weight: 600; }
.aria-empty-state { text-align: center; padding: 48px 24px; color: var(--text-muted); }
.aria-empty-icon { font-size: 3rem; margin-bottom: 16px; opacity: 0.5; }
.aria-empty-text { font-size: 0.95rem; color: var(--text-muted); }

.aria-audio-info { display: flex; gap: 24px; padding: 16px 20px; background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 16px; }
.aria-audio-stat { text-align: center; flex: 1; }
.aria-audio-stat-value { font-family: var(--font-mono); font-weight: 600; font-size: 1.1rem; color: var(--accent); }
.aria-audio-stat-label { font-size: 0.7rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em; }

::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border-active); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }
</style>
"""


def inject_theme():
    """Inject the ARIA theme CSS into the Streamlit app."""
    import streamlit as st
    st.markdown(THEME_CSS, unsafe_allow_html=True)
