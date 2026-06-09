import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Metis Dashboard", page_icon="M", layout="wide", initial_sidebar_state="expanded")

ICONS = {
    "revenue": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "orders": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 01-8 0"/></svg>',
    "conversion": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "customers": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87"/><path d="M16 3.13a4 4 0 010 7.75"/></svg>',
    "target": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "trending": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>',
    "search": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
}

CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    .stApp { background: linear-gradient(160deg, #dbeafe 0%, #e0f2fe 25%, #ccfbf1 50%, #d1fae5 75%, #ecfdf5 100%); background-attachment: fixed; }
    #MainMenu { visibility: hidden !important; }
    footer { display: none !important; }
    .stDeployButton, [data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none !important; }
    header[data-testid="stHeader"] { background: transparent !important; }

    /* SIDEBAR */
    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0c1222 0%, #162032 50%, #1a2940 100%) !important; border-right: none; box-shadow: 4px 0 24px rgba(0,0,0,0.15); }
    section[data-testid="stSidebar"] * { color: #94a3b8 !important; }
    section[data-testid="stSidebar"] .stRadio label, section[data-testid="stSidebar"] .stSelectbox label { color: #475569 !important; font-weight: 600; font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.12em; }
    section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.06) !important; }
    section[data-testid="stSidebar"] .stRadio > div > label { padding: 8px 12px; border-radius: 8px; transition: all 0.2s ease; font-size: 0.82rem !important; font-weight: 500 !important; color: #cbd5e1 !important; letter-spacing: 0 !important; text-transform: none !important; }
    section[data-testid="stSidebar"] .stRadio > div > label:hover { background: rgba(255,255,255,0.06); color: #f1f5f9 !important; }
    section[data-testid="stSidebar"] .stSelectbox > div > div { background: rgba(255,255,255,0.05); border-color: rgba(255,255,255,0.08); border-radius: 12px; }

    [data-testid="stMetric"] { display: none; }

    /* CARD CONTAINERS */
    [data-testid="stVerticalBlock"] > div:has(> [data-testid="stContainer"]) [data-testid="stContainer"] { background: rgba(255,255,255,0.72); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.8); border-radius: 20px; box-shadow: 0 1px 2px rgba(0,0,0,0.02), 0 4px 16px rgba(0,0,0,0.04), 0 12px 40px rgba(0,0,0,0.03); padding: 28px; transition: all 0.3s cubic-bezier(0.4,0,0.2,1); }
    [data-testid="stVerticalBlock"] > div:has(> [data-testid="stContainer"]) [data-testid="stContainer"]:hover { box-shadow: 0 2px 4px rgba(0,0,0,0.03), 0 8px 24px rgba(0,0,0,0.06), 0 20px 60px rgba(0,0,0,0.05); transform: translateY(-2px); }

    /* TABS */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; background: rgba(255,255,255,0.4); border-radius: 14px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 20px; font-weight: 600; font-size: 0.82rem; color: #64748b; transition: all 0.2s ease; }
    .stTabs [aria-selected="true"] { background: white; color: #0f172a; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }

    /* FILE UPLOADER */
    [data-testid="stFileUploader"] { background: rgba(255,255,255,0.5); border-radius: 20px; padding: 20px; border: 2px dashed rgba(20,184,166,0.25); transition: all 0.3s ease; }
    [data-testid="stFileUploader"]:hover { border-color: rgba(20,184,166,0.5); background: rgba(255,255,255,0.7); }

    /* BUTTONS */
    .stButton > button { background: linear-gradient(135deg, #14b8a6, #0ea5e9); color: white; border: none; border-radius: 12px; padding: 10px 24px; font-weight: 600; font-size: 0.82rem; transition: all 0.25s cubic-bezier(0.4,0,0.2,1); box-shadow: 0 2px 8px rgba(20,184,166,0.25); }
    .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(20,184,166,0.35); }
    .stDownloadButton > button { background: rgba(255,255,255,0.7); color: #0f172a; border: 1px solid rgba(0,0,0,0.08); border-radius: 12px; font-weight: 600; }
    .stDownloadButton > button:hover { background: white; box-shadow: 0 4px 12px rgba(0,0,0,0.06); transform: translateY(-1px); }

    [data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }

    /* TEXT INPUT (Customers search) */
    .stTextInput > div > div > input { border-radius: 50px !important; padding: 12px 20px !important; border: 1px solid rgba(255,255,255,0.8) !important; background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(16px); font-family: 'Inter', sans-serif; font-size: 0.88rem; transition: all 0.3s ease; box-shadow: 0 1px 4px rgba(0,0,0,0.03); }
    .stTextInput > div > div > input:focus { border-color: rgba(20,184,166,0.5) !important; box-shadow: 0 2px 16px rgba(20,184,166,0.1) !important; }
    .stTextInput > div > div > input::placeholder { color: #94a3b8; }

    /* HEADER */
    .metis-header { margin-bottom: 8px; }
    .metis-header h1 { font-size: 1.65rem; font-weight: 800; color: #0f172a; letter-spacing: -0.03em; margin: 0; }
    .metis-header p { font-size: 0.82rem; color: #94a3b8; margin: 6px 0 0 0; }

    /* SEARCH BAR — PILL SHAPE */
    .search-bar-wrap { margin-bottom: 24px; }
    .search-bar { display: flex; align-items: center; gap: 12px; background: rgba(255,255,255,0.75); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.85); border-radius: 50px; padding: 13px 22px; transition: all 0.3s cubic-bezier(0.4,0,0.2,1); box-shadow: 0 1px 4px rgba(0,0,0,0.03); }
    .search-bar:hover, .search-bar:focus-within { border-color: rgba(20,184,166,0.4); box-shadow: 0 2px 16px rgba(20,184,166,0.1); transform: translateY(-1px); }
    .search-bar input { border: none; outline: none; background: transparent; font-family: 'Inter', sans-serif; font-size: 0.88rem; color: #0f172a; width: 100%; }
    .search-bar input::placeholder { color: #b0bec5; }
    .search-bar .search-icon { flex-shrink: 0; opacity: 0.45; }
    .search-bar .search-shortcut { flex-shrink: 0; background: rgba(0,0,0,0.04); border-radius: 8px; padding: 3px 10px; font-size: 0.62rem; font-weight: 700; color: #94a3b8; letter-spacing: 0.04em; }

    /* KPI GRID */
    .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
    @media (max-width: 768px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }

    /* KPI CARDS — ANIMATED ENTRY */
    @keyframes cardSlideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
    .kpi-card { background: rgba(255,255,255,0.78); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.85); border-radius: 18px; padding: 24px; transition: all 0.35s cubic-bezier(0.4,0,0.2,1); cursor: default; position: relative; overflow: hidden; animation: cardSlideUp 0.5s cubic-bezier(0.4,0,0.2,1) both; }
    .kpi-card:nth-child(1) { animation-delay: 0s; }
    .kpi-card:nth-child(2) { animation-delay: 0.08s; }
    .kpi-card:nth-child(3) { animation-delay: 0.16s; }
    .kpi-card:nth-child(4) { animation-delay: 0.24s; }
    .kpi-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px; border-radius: 18px 18px 0 0; opacity: 0; transition: opacity 0.3s ease; }
    .kpi-card:hover { transform: translateY(-6px) scale(1.01); box-shadow: 0 8px 30px rgba(0,0,0,0.08), 0 20px 60px rgba(0,0,0,0.05); }
    .kpi-card:hover::before { opacity: 1; }
    .kpi-card.accent-teal::before { background: linear-gradient(90deg, #14b8a6, #2dd4bf); }
    .kpi-card.accent-blue::before { background: linear-gradient(90deg, #0ea5e9, #38bdf8); }
    .kpi-card.accent-violet::before { background: linear-gradient(90deg, #8b5cf6, #a78bfa); }
    .kpi-card.accent-amber::before { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
    .kpi-icon-wrap { width: 40px; height: 40px; border-radius: 12px; display: flex; align-items: center; justify-content: center; margin-bottom: 14px; transition: transform 0.3s ease; }
    .kpi-card:hover .kpi-icon-wrap { transform: scale(1.15) rotate(-5deg); }
    .kpi-icon-wrap.teal { background: rgba(20,184,166,0.1); color: #14b8a6; }
    .kpi-icon-wrap.blue { background: rgba(14,165,233,0.1); color: #0ea5e9; }
    .kpi-icon-wrap.violet { background: rgba(139,92,246,0.1); color: #8b5cf6; }
    .kpi-icon-wrap.amber { background: rgba(245,158,11,0.1); color: #f59e0b; }
    .kpi-label { font-size: 0.68rem; font-weight: 700; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 6px; }
    .kpi-value { font-size: 1.9rem; font-weight: 800; color: #0f172a; letter-spacing: -0.03em; line-height: 1.15; margin-bottom: 6px; }
    .kpi-delta { font-size: 0.75rem; font-weight: 600; display: inline-flex; align-items: center; gap: 3px; padding: 2px 8px; border-radius: 8px; }
    .kpi-delta.positive { color: #059669; background: rgba(5,150,105,0.08); }
    .kpi-delta.negative { color: #dc2626; background: rgba(220,38,38,0.08); }
    .kpi-sparkline { margin-top: 12px; opacity: 0.6; transition: opacity 0.4s ease; }
    .kpi-card:hover .kpi-sparkline { opacity: 1; }

    /* CARD HEADERS */
    .card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
    .card-title { font-size: 0.95rem; font-weight: 700; color: #0f172a; }
    .card-subtitle { font-size: 0.72rem; color: #94a3b8; margin-top: 2px; }
    .card-link { font-size: 0.75rem; font-weight: 600; color: #14b8a6; text-decoration: none; cursor: pointer; transition: color 0.2s; }
    .card-link:hover { color: #0d9488; }
    .badge { display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px; border-radius: 8px; font-size: 0.7rem; font-weight: 600; }
    .badge.green { background: rgba(5,150,105,0.08); color: #059669; }
    .badge.blue { background: rgba(14,165,233,0.08); color: #0ea5e9; }

    /* FUNNEL — ANIMATED BARS */
    .funnel-wrap { padding: 8px 0; }
    @keyframes barGrow { from { width: 0%; } }
    .funnel-stage { display: flex; align-items: center; gap: 14px; margin-bottom: 10px; transition: transform 0.25s cubic-bezier(0.4,0,0.2,1); }
    .funnel-stage:hover { transform: translateX(6px) scale(1.02); }
    .funnel-label { width: 80px; text-align: right; font-size: 0.72rem; font-weight: 600; color: #64748b; flex-shrink: 0; }
    .funnel-bar-bg { flex: 1; background: rgba(0,0,0,0.03); border-radius: 12px; height: 40px; position: relative; overflow: hidden; }
    .funnel-bar { height: 100%; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700; color: white; transition: box-shadow 0.3s ease; position: relative; overflow: hidden; animation: barGrow 1s cubic-bezier(0.4,0,0.2,1) both; }
    .funnel-bar::after { content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: linear-gradient(180deg, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0) 55%); border-radius: 12px; }
    .funnel-stage:hover .funnel-bar { box-shadow: 0 4px 20px rgba(0,0,0,0.15); }
    .funnel-stage:nth-child(1) .funnel-bar { animation-delay: 0.1s; }
    .funnel-stage:nth-child(2) .funnel-bar { animation-delay: 0.2s; }
    .funnel-stage:nth-child(3) .funnel-bar { animation-delay: 0.3s; }
    .funnel-stage:nth-child(4) .funnel-bar { animation-delay: 0.4s; }
    .funnel-stage:nth-child(5) .funnel-bar { animation-delay: 0.5s; }
    .funnel-value { font-size: 0.68rem; font-weight: 500; color: #94a3b8; width: 48px; flex-shrink: 0; }

    /* CHART CONTAINER ANIMATION */
    @keyframes fadeInUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
    [data-testid="stVerticalBlock"] > div:has(> [data-testid="stContainer"]) [data-testid="stContainer"] { animation: fadeInUp 0.6s cubic-bezier(0.4,0,0.2,1) both; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def sparkline_svg(values, color="#14b8a6", width=120, height=28):
    if not values or len(values) < 2:
        return ""
    mn, mx = min(values), max(values)
    rng = mx - mn if mx != mn else 1
    pts = []
    for i, v in enumerate(values):
        x = (i / (len(values) - 1)) * width
        y = height - ((v - mn) / rng) * (height - 4) - 2
        pts.append(f"{x:.1f},{y:.1f}")
    polyline = " ".join(pts)
    fill_pts = f"0,{height} " + polyline + f" {width},{height}"
    cid = color.replace("#", "")
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" class="kpi-sparkline">'
            f'<defs><linearGradient id="sg{cid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="0.3"/>'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="0"/>'
            f'</linearGradient></defs>'
            f'<polygon points="{fill_pts}" fill="url(#sg{cid})" />'
            f'<polyline points="{polyline}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'</svg>')


def render_kpi(icon_html, label, value, delta_text, delta_positive=True, accent="teal", sparkline_vals=None, spark_color="#14b8a6"):
    delta_cls = "positive" if delta_positive else "negative"
    arrow = "&#9650;" if delta_positive else "&#9660;"
    spark = sparkline_svg(sparkline_vals, spark_color) if sparkline_vals else ""
    spark_html = f'<div>{spark}</div>' if spark else ""
    return (f'<div class="kpi-card accent-{accent}">'
            f'<div class="kpi-icon-wrap {accent}">{icon_html}</div>'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'<span class="kpi-delta {delta_cls}">{arrow} {delta_text}</span>'
            f'{spark_html}</div>')


def render_search_bar(placeholder="Search customers, metrics, reports..."):
    return (f'<div class="search-bar-wrap"><div class="search-bar">'
            f'<div class="search-icon">{ICONS["search"]}</div>'
            f'<input type="text" placeholder="{placeholder}" />'
            f'<div class="search-shortcut">&#8984;K</div>'
            f'</div></div>')


def render_funnel(stages, values):
    max_val = max(values)
    colors = [
        "linear-gradient(90deg, #14b8a6, #2dd4bf)",
        "linear-gradient(90deg, #0ea5e9, #38bdf8)",
        "linear-gradient(90deg, #8b5cf6, #a78bfa)",
        "linear-gradient(90deg, #f59e0b, #fbbf24)",
        "linear-gradient(90deg, #ef4444, #f87171)",
    ]
    html = '<div class="funnel-wrap">'
    for i, (stage, val) in enumerate(zip(stages, values)):
        pct = val / max_val * 100
        pct_total = val / values[0] * 100
        html += (f'<div class="funnel-stage">'
                 f'<div class="funnel-label">{stage}</div>'
                 f'<div class="funnel-bar-bg">'
                 f'<div class="funnel-bar" style="width:{pct}%; background:{colors[i % len(colors)]};">'
                 f'{val:,} &middot; {pct_total:.0f}%</div></div>'
                 f'<div class="funnel-value">{pct_total:.0f}%</div></div>')
    html += '</div>'
    return html


CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#64748b", size=12),
    margin=dict(l=0, r=0, t=36, b=0), hovermode="x unified",
    hoverlabel=dict(bgcolor="white", font_size=13, font_family="Inter", bordercolor="rgba(0,0,0,0.06)"),
    xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=11, color="#94a3b8")),
    yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.04)", zeroline=False, tickfont=dict(size=11, color="#94a3b8")),
    showlegend=False,
)
_CLN = {k: v for k, v in CHART_LAYOUT.items() if k != "showlegend"}


def area_chart(df, x, y, color="#14b8a6", h=340):
    fig = px.area(df, x=x, y=y, color_discrete_sequence=[color])
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    fig.update_traces(fill='tozeroy', fillcolor=f'rgba({r},{g},{b},0.06)', line=dict(width=2.5, shape='spline'),
                      mode='lines+markers', marker=dict(size=6, color=color, line=dict(width=2, color='white')),
                      hovertemplate='<b>%{x}</b><br>$%{y:,.0f}<extra></extra>')
    fig.update_layout(**CHART_LAYOUT, height=h,
                      transition=dict(duration=500, easing='cubic-in-out'))
    return fig


def bar_chart(df, x, y, color="#14b8a6", h=340):
    fig = px.bar(df, x=x, y=y, color_discrete_sequence=[color])
    fig.update_traces(marker=dict(cornerradius=6, line=dict(width=0)),
                      hovertemplate='<b>%{x}</b><br>%{y}<extra></extra>')
    fig.update_layout(**CHART_LAYOUT, height=h,
                      transition=dict(duration=500, easing='cubic-in-out'))
    return fig


def donut_chart(labels, values, colors=None, h=340):
    if not colors:
        colors = ["#14b8a6", "#0ea5e9", "#8b5cf6", "#f59e0b", "#ef4444"]
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=0.65, pull=[0.02]*len(labels),
        marker=dict(colors=colors[:len(labels)], line=dict(color='white', width=3)),
        textinfo='label+percent', textfont=dict(size=11, family="Inter"),
        hovertemplate='<b>%{label}</b><br>%{value} (%{percent})<extra></extra>'))
    fig.update_layout(**_CLN, height=h, showlegend=True, legend=dict(font=dict(size=11)))
    return fig


def marketing_mix_chart(h=340):
    labels = ["Paid Social", "Google Ads", "Content & SEO", "Email Campaigns", "Events", "Referral"]
    values = [2600, 1800, 1400, 900, 600, 400]
    colors = ["#14b8a6", "#0ea5e9", "#8b5cf6", "#f59e0b", "#ef4444", "#6366f1"]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.62, pull=[0.04]*6,
        marker=dict(colors=colors, line=dict(color='white', width=3)),
        textinfo='label+percent', textposition='outside',
        textfont=dict(size=11, family="Inter", color="#475569"),
        hovertemplate='<b>%{label}</b><br>$%{value:,.0f}<br>%{percent}<extra></extra>',
        rotation=90,
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#64748b"),
        margin=dict(l=20, r=20, t=10, b=10), height=h, showlegend=False,
        annotations=[dict(
            text='<b>$7,700</b><br><span style="font-size:11px;color:#94a3b8">Monthly</span>',
            x=0.5, y=0.5, font=dict(size=18, color="#0f172a", family="Inter"), showarrow=False)],
    )
    return fig


def load_data():
    cp = os.path.join("data", "sample_customers.csv")
    rp = os.path.join("data", "sample_revenue.csv")
    c = pd.read_csv(cp) if os.path.exists(cp) else pd.DataFrame()
    r = pd.read_csv(rp) if os.path.exists(rp) else pd.DataFrame()
    return c, r


customers_df, revenue_df = load_data()
if "up_cust" in st.session_state:
    customers_df = st.session_state["up_cust"]
if "up_rev" in st.session_state:
    revenue_df = st.session_state["up_rev"]

with st.sidebar:
    st.markdown("""<div style="text-align:center; padding: 24px 0 8px 0;">
        <div style="width:56px; height:56px; border-radius:16px; background: linear-gradient(135deg, #14b8a6, #0ea5e9); display:inline-flex; align-items:center; justify-content:center; box-shadow: 0 6px 20px rgba(20,184,166,0.35);">
            <span style="color:white; font-weight:900; font-size:1.6rem; font-family:Inter;">M</span>
        </div>
        <div style="font-size:1.3rem; font-weight:800; color:#f0f6fc !important; letter-spacing:-0.02em; margin-top:12px;">Metis</div>
        <div style="font-size:0.68rem; font-weight:600; color:#475569 !important; text-transform:uppercase; letter-spacing:0.14em; margin-top:2px;">Analytics Platform</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("NAVIGATION", ["Dashboard", "Customers", "Analytics", "Upload Data", "Settings"], label_visibility="visible")
    st.markdown("---")
    st.markdown('<p style="font-size:0.62rem;font-weight:700;color:#475569 !important;text-transform:uppercase;letter-spacing:0.12em;">Date Range</p>', unsafe_allow_html=True)
    date_range = st.selectbox("Period", ["Last 30 Days", "Last 90 Days", "Last 6 Months", "Last 12 Months", "All Time"], index=3, label_visibility="collapsed")
    st.markdown('<p style="font-size:0.62rem;font-weight:700;color:#475569 !important;text-transform:uppercase;letter-spacing:0.12em;margin-top:16px;">Segment</p>', unsafe_allow_html=True)
    seg = st.selectbox("Seg", ["All Segments", "Students", "Professionals"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown('<div style="text-align:center;padding:8px 0;"><div style="font-size:0.6rem;color:#334155 !important;">Powered by <span style="font-weight:700;color:#64748b !important;">Metis</span></div></div>', unsafe_allow_html=True)

filt = customers_df[customers_df["segment"] == seg] if seg != "All Segments" and not customers_df.empty else customers_df

if page == "Dashboard":
    st.markdown('<div class="metis-header"><h1>Dashboard</h1><p>Real-time overview of your business performance</p></div>', unsafe_allow_html=True)
    st.markdown(render_search_bar("Search metrics, customers, reports..."), unsafe_allow_html=True)
    if not revenue_df.empty:
        lat = revenue_df.iloc[-1]
        prev = revenue_df.iloc[-2] if len(revenue_df) > 1 else lat
        rev_d = ((lat["revenue"] - prev["revenue"]) / prev["revenue"] * 100)
        ord_d = ((lat["orders"] - prev["orders"]) / prev["orders"] * 100)
        conv = (lat["new_customers"] / lat["leads"] * 100) if lat["leads"] > 0 else 0
        aclv = filt["total_spent"].mean() if not filt.empty else 0
        kpi_html = '<div class="kpi-grid">'
        kpi_html += render_kpi(ICONS["revenue"], "Monthly Revenue", f"${lat['revenue']:,.0f}", f"{rev_d:+.1f}% vs last month", rev_d >= 0, "teal", revenue_df["revenue"].tolist(), "#14b8a6")
        kpi_html += render_kpi(ICONS["orders"], "Total Orders", f"{int(lat['orders']):,}", f"{ord_d:+.1f}% vs last month", ord_d >= 0, "blue", revenue_df["orders"].tolist(), "#0ea5e9")
        kpi_html += render_kpi(ICONS["conversion"], "Conversion Rate", f"{conv:.1f}%", "Leads to Customers", True, "violet", revenue_df["new_customers"].tolist(), "#8b5cf6")
        kpi_html += render_kpi(ICONS["customers"], "Avg. Lifetime Value", f"${aclv:,.0f}", f"{len(filt)} active customers", True, "amber", revenue_df["revenue"].tolist(), "#f59e0b")
        kpi_html += '</div>'
        st.markdown(kpi_html, unsafe_allow_html=True)
        c1, c2 = st.columns([3, 2], gap="medium")
        with c1:
            with st.container(border=True):
                st.markdown('<div class="card-header"><div><div class="card-title">Revenue Trend</div><div class="card-subtitle">12-month performance overview</div></div><span class="card-link">View details</span></div>', unsafe_allow_html=True)
                st.plotly_chart(area_chart(revenue_df, "month", "revenue"), use_container_width=True)
        with c2:
            with st.container(border=True):
                st.markdown('<div class="card-header"><div><div class="card-title">Customer Segments</div><div class="card-subtitle">Distribution by type</div></div><span class="card-link">See all</span></div>', unsafe_allow_html=True)
                if not filt.empty:
                    sc = filt["segment"].value_counts()
                    st.plotly_chart(donut_chart(sc.index.tolist(), sc.values.tolist()), use_container_width=True)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        c3, c4 = st.columns(2, gap="medium")
        with c3:
            with st.container(border=True):
                st.markdown('<div class="card-header"><div><div class="card-title">Marketing Mix</div><div class="card-subtitle">Budget allocation by channel</div></div><span class="badge green">On track</span></div>', unsafe_allow_html=True)
                st.plotly_chart(marketing_mix_chart(340), use_container_width=True)
        with c4:
            with st.container(border=True):
                st.markdown('<div class="card-header"><div><div class="card-title">Sales Funnel</div><div class="card-subtitle">Lead conversion pipeline</div></div><span class="card-link">See all</span></div>', unsafe_allow_html=True)
                st.markdown(render_funnel(["Leads", "Contacted", "Qualified", "Proposal", "Closed"], [198, 142, 89, 47, 29]), unsafe_allow_html=True)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Marketing ROI</div><div class="card-subtitle">Revenue vs Ad Spend</div></div><span class="badge green">Healthy</span></div>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=revenue_df["month"], y=revenue_df["revenue"], name="Revenue",
                                     line=dict(color="#14b8a6", width=3, shape='spline'), fill='tozeroy',
                                     fillcolor='rgba(20,184,166,0.05)', mode='lines+markers',
                                     marker=dict(size=7, color="#14b8a6", line=dict(width=2, color='white')),
                                     hovertemplate='<b>Revenue</b><br>$%{y:,.0f}<extra></extra>'))
            fig.add_trace(go.Scatter(x=revenue_df["month"], y=revenue_df["marketing_spend"], name="Ad Spend",
                                     line=dict(color="#f59e0b", width=3, dash="dot", shape='spline'),
                                     mode='lines+markers',
                                     marker=dict(size=7, color="#f59e0b", line=dict(width=2, color='white')),
                                     hovertemplate='<b>Ad Spend</b><br>$%{y:,.0f}<extra></extra>'))
            fig.update_layout(**_CLN, height=280, showlegend=True, legend=dict(orientation="h", y=1.15, x=0, font=dict(size=11)),
                             transition=dict(duration=500, easing='cubic-in-out'))
            st.plotly_chart(fig, use_container_width=True)

elif page == "Customers":
    st.markdown('<div class="metis-header"><h1>Customers</h1><p>Manage and explore your customer base</p></div>', unsafe_allow_html=True)
    search_query = st.text_input("Search", placeholder="Search customers by name...", label_visibility="collapsed", key="cust_search")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    display_df = filt.copy()
    if search_query and not display_df.empty:
        display_df = display_df[display_df["name"].str.lower().str.contains(search_query.lower(), na=False)]
    if not display_df.empty:
        kpi_html = '<div class="kpi-grid" style="grid-template-columns:repeat(3,1fr);">'
        kpi_html += render_kpi(ICONS["customers"], "Total Customers", str(len(display_df)), seg, True, "teal")
        kpi_html += render_kpi(ICONS["revenue"], "Avg. Spend", f"${display_df['total_spent'].mean():,.0f}", "Per customer", True, "blue")
        kpi_html += render_kpi(ICONS["orders"], "Avg. Orders", f"{display_df['total_orders'].mean():.0f}", "Per customer", True, "violet")
        kpi_html += '</div>'
        st.markdown(kpi_html, unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Customer Leaderboard</div><div class="card-subtitle">Ranked by lifetime spend</div></div><span class="badge blue">Top performers</span></div>', unsafe_allow_html=True)
            ddf = display_df.sort_values("total_spent", ascending=False).reset_index(drop=True)
            ddf.index = ddf.index + 1
            ddf.index.name = "Rank"
            st.dataframe(ddf[["name", "segment", "total_orders", "total_spent", "last_visit"]], use_container_width=True,
                column_config={"name": st.column_config.TextColumn("Customer"), "segment": st.column_config.TextColumn("Segment"),
                    "total_orders": st.column_config.NumberColumn("Orders", format="%d"),
                    "total_spent": st.column_config.NumberColumn("Total Spent", format="$%.2f"),
                    "last_visit": st.column_config.TextColumn("Last Visit")}, height=440)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Spend Distribution</div><div class="card-subtitle">Revenue by customer</div></div></div>', unsafe_allow_html=True)
            fig = bar_chart(display_df.sort_values("total_spent", ascending=True), "total_spent", "name", "#8b5cf6", 400)
            fig.update_layout(yaxis_title="", xaxis_title="Total Spent ($)")
            st.plotly_chart(fig, use_container_width=True)
    else:
        if search_query:
            st.info(f"No customers found matching **'{search_query}'**")
        else:
            st.info("No customer data. Go to Upload Data to import a CSV.")

elif page == "Analytics":
    st.markdown('<div class="metis-header"><h1>Analytics</h1><p>CLV Model & Business Intelligence</p></div>', unsafe_allow_html=True)
    st.markdown(render_search_bar("Search metrics, segments, formulas..."), unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="card-header"><div><div class="card-title">CLV Calculator</div><div class="card-subtitle">Adjust assumptions to model customer value</div></div><span class="badge green">Interactive</span></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown("**Student Segment**")
            sa = st.slider("Avg Order ($)", 5.0, 30.0, 13.50, 0.50, key="sa")
            sf = st.slider("Orders/Month", 1, 20, 6, key="sf")
            sl = st.slider("Lifespan (mo)", 1, 60, 18, key="sl")
            sm = st.slider("Margin (%)", 30, 90, 65, key="sm")
            sc = st.slider("Churn (%)", 1.0, 15.0, 5.5, 0.1, key="sc")
        with c2:
            st.markdown("**Professional Segment**")
            pa = st.slider("Avg Order ($)", 5.0, 30.0, 15.50, 0.50, key="pa")
            pf = st.slider("Orders/Month", 1, 20, 10, key="pf")
            pl = st.slider("Lifespan (mo)", 1, 60, 30, key="pl")
            pm = st.slider("Margin (%)", 30, 90, 65, key="pm")
            pc = st.slider("Churn (%)", 1.0, 15.0, 3.3, 0.1, key="pc")
    s_gp = sa * sf * (sm / 100)
    s_clv = s_gp / (sc / 100) if sc > 0 else 0
    p_gp = pa * pf * (pm / 100)
    p_clv = p_gp / (pc / 100) if pc > 0 else 0
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    kpi_html = '<div class="kpi-grid">'
    kpi_html += render_kpi(ICONS["target"], "Student CLV", f"${s_clv:,.0f}", f"${s_gp:.0f}/mo profit", True, "teal")
    kpi_html += render_kpi(ICONS["target"], "Pro CLV", f"${p_clv:,.0f}", f"${p_gp:.0f}/mo profit", True, "blue")
    kpi_html += render_kpi(ICONS["trending"], "Student LTV:CAC", f"{s_clv/20:.1f}x", "Target: 3x+", s_clv/20 >= 3, "violet")
    kpi_html += render_kpi(ICONS["trending"], "Pro LTV:CAC", f"{p_clv/40:.1f}x", "Target: 3x+", p_clv/40 >= 3, "amber")
    kpi_html += '</div>'
    st.markdown(kpi_html, unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="card-header"><div><div class="card-title">Segment Comparison</div><div class="card-subtitle">Side-by-side metrics</div></div></div>', unsafe_allow_html=True)
        cdf = pd.DataFrame({"Segment": ["Students", "Professionals"], "CLV": [s_clv, p_clv], "Monthly Revenue": [sa*sf, pa*pf], "Monthly Profit": [s_gp, p_gp]})
        fig = px.bar(cdf, x="Segment", y=["CLV", "Monthly Revenue", "Monthly Profit"], barmode="group", color_discrete_sequence=["#14b8a6", "#0ea5e9", "#8b5cf6"])
        fig.update_traces(marker=dict(cornerradius=6))
        fig.update_layout(**_CLN, height=360, showlegend=True, legend=dict(orientation="h", y=1.12, font=dict(size=11)),
                         transition=dict(duration=500, easing='cubic-in-out'))
        st.plotly_chart(fig, use_container_width=True)

elif page == "Upload Data":
    st.markdown('<div class="metis-header"><h1>Upload Data</h1><p>Import CSV files to populate your dashboard</p></div>', unsafe_allow_html=True)
    st.markdown(render_search_bar("Search file types, templates..."), unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["Customer Data", "Revenue Data", "Templates"])
    with tab1:
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Customer CSV</div><div class="card-subtitle">Required: customer_id, name, segment, join_date, total_orders, total_spent, last_visit</div></div></div>', unsafe_allow_html=True)
            uf = st.file_uploader("Drop file here", type=["csv"], key="cu")
            if uf:
                try:
                    df = pd.read_csv(uf)
                    req = ["customer_id", "name", "segment", "total_orders", "total_spent"]
                    miss = [c for c in req if c not in df.columns]
                    if miss:
                        st.error(f"Missing: **{', '.join(miss)}**")
                    else:
                        st.session_state["up_cust"] = df
                        st.success(f"Loaded **{len(df)}** customers")
                        st.dataframe(df.head(10), use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
    with tab2:
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Revenue CSV</div><div class="card-subtitle">Required: month, revenue, new_customers, orders, marketing_spend, leads</div></div></div>', unsafe_allow_html=True)
            uf2 = st.file_uploader("Drop file here", type=["csv"], key="ru")
            if uf2:
                try:
                    df = pd.read_csv(uf2)
                    req = ["month", "revenue", "orders"]
                    miss = [c for c in req if c not in df.columns]
                    if miss:
                        st.error(f"Missing: **{', '.join(miss)}**")
                    else:
                        st.session_state["up_rev"] = df
                        st.success(f"Loaded **{len(df)}** months")
                        st.dataframe(df.head(10), use_container_width=True)
                except Exception as e:
                    st.error(f"Error: {e}")
    with tab3:
        with st.container(border=True):
            st.markdown('<div class="card-header"><div><div class="card-title">Download Templates</div><div class="card-subtitle">Fill these in and upload above</div></div></div>', unsafe_allow_html=True)
            ct = pd.DataFrame({"customer_id": ["C001"], "name": ["Jane Doe"], "segment": ["Professional"], "join_date": ["2024-01-15"], "total_orders": [50], "total_spent": [775.0], "last_visit": ["2026-06-01"]})
            rt = pd.DataFrame({"month": ["2026-01"], "revenue": [10000], "new_customers": [30], "orders": [800], "marketing_spend": [1500], "leads": [120]})
            cc1, cc2 = st.columns(2, gap="medium")
            with cc1:
                st.download_button("Customer Template", ct.to_csv(index=False), "customer_template.csv", "text/csv", use_container_width=True)
            with cc2:
                st.download_button("Revenue Template", rt.to_csv(index=False), "revenue_template.csv", "text/csv", use_container_width=True)

elif page == "Settings":
    st.markdown('<div class="metis-header"><h1>Settings</h1><p>Configure your dashboard</p></div>', unsafe_allow_html=True)
    st.markdown(render_search_bar("Search settings..."), unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="card-header"><div><div class="card-title">Business Information</div><div class="card-subtitle">Company details</div></div></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.text_input("Business Name", value="VCS Kitchen")
            st.text_input("Email", value="hello@vcskitchen.com")
        with c2:
            st.text_input("Location", value="Scottsdale, AZ")
            st.selectbox("Industry", ["Fast-Casual", "QSR", "Fine Dining", "Food Truck", "Other"])
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="card-header"><div><div class="card-title">CLV Defaults</div><div class="card-subtitle">Acquisition cost baselines</div></div></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.number_input("Student CAC ($)", value=20.0, step=1.0)
        with c2:
            st.number_input("Professional CAC ($)", value=40.0, step=1.0)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="card-header"><div><div class="card-title">Reset Data</div><div class="card-subtitle">Clear uploads, revert to sample data</div></div></div>', unsafe_allow_html=True)
        if st.button("Reset to Sample Data"):
            for k in ["up_cust", "up_rev"]:
                if k in st.session_state:
                    del st.session_state[k]
            st.success("Reset complete. Refresh the page.")
