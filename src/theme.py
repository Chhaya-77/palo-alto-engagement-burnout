"""Dark 'operations console' theme: palette, Plotly template, CSS, HTML tiles."""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

_REV = 3

# ---------------------------------------------------------------- palette
BG = "#0b1220"
PANEL = "#0f172a"
PANEL_2 = "#111d33"
BORDER = "rgba(56, 189, 248, 0.16)"
TEXT = "#e2e8f0"
MUTED = "#8fa3bf"
CYAN = "#22d3ee"
BLUE = "#3b82f6"
TEAL = "#2dd4bf"
VIOLET = "#a78bfa"
AMBER = "#f59e0b"
ROSE = "#fb7185"
GREEN = "#34d399"

TIER_COLORS = {"Low": GREEN, "Medium": AMBER, "High": ROSE}
SEQ_CYAN = [
    [0.0, "#0b1a2b"],
    [0.35, "#0e3a52"],
    [0.65, "#0e7490"],
    [0.85, "#22d3ee"],
    [1.0, "#a5f3fc"],
]

FONT = (
    "Inter, 'Segoe UI', ui-sans-serif, system-ui, -apple-system, "
    "'Helvetica Neue', Arial, sans-serif"
)


def register_template() -> None:
    """Register and activate the custom dark Plotly template."""
    template = go.layout.Template(
        layout=go.Layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family=FONT, color=TEXT, size=12),
            colorway=[CYAN, BLUE, VIOLET, TEAL, AMBER, ROSE, GREEN],
            margin=dict(l=12, r=12, t=44, b=12),
            hoverlabel=dict(
                bgcolor="#0d1a2d",
                bordercolor=CYAN,
                font=dict(family=FONT, color=TEXT, size=12),
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(color=MUTED, size=11),
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
            ),
            xaxis=dict(
                gridcolor="rgba(148,163,184,0.10)",
                zerolinecolor="rgba(148,163,184,0.25)",
                linecolor="rgba(148,163,184,0.22)",
                tickfont=dict(color=MUTED, size=11),
                title=dict(font=dict(color=MUTED, size=11)),
                automargin=True,
            ),
            yaxis=dict(
                gridcolor="rgba(148,163,184,0.10)",
                zerolinecolor="rgba(148,163,184,0.25)",
                linecolor="rgba(148,163,184,0.22)",
                tickfont=dict(color=MUTED, size=11),
                title=dict(font=dict(color=MUTED, size=11)),
                automargin=True,
            ),
            title=dict(font=dict(size=14, color="#dbeafe"), x=0.01, xanchor="left"),
            colorscale=dict(sequential=SEQ_CYAN),
        )
    )
    pio.templates["palo_dark"] = template
    pio.templates.default = "palo_dark"


CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  html, body, [class*="css"] {{ font-family: {FONT}; }}

  .stApp {{
    background:
      radial-gradient(1100px 520px at 12% -8%, rgba(34,211,238,0.10), transparent 62%),
      radial-gradient(900px 480px at 88% -4%, rgba(59,130,246,0.12), transparent 58%),
      radial-gradient(800px 600px at 50% 108%, rgba(167,139,250,0.06), transparent 65%),
      {BG};
    color: {TEXT};
  }}
  .block-container {{
    padding: clamp(1rem, 2vw, 1.6rem) clamp(0.75rem, 2vw, 2rem) 3rem clamp(0.75rem, 2vw, 2rem);
    max-width: 1500px;
  }}

  section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0a1120 0%, #0a101c 100%);
    border-right: 1px solid {BORDER};
  }}
  section[data-testid="stSidebar"] .block-container {{ padding-top: 1.4rem; }}

  h1, h2, h3, h4 {{ color: #f1f5f9; letter-spacing: -0.01em; }}

  .eyebrow {{
    font-size: 0.70rem; letter-spacing: 0.24em; text-transform: uppercase;
    color: {CYAN}; font-weight: 600; margin-bottom: 0.35rem;
  }}
  .hero-title {{
    font-size: clamp(1.35rem, 3.2vw, 2.05rem); font-weight: 700; line-height: 1.15; color: #f8fafc;
    margin: 0 0 0.35rem 0;
  }}
  .hero-title .accent {{
    background: linear-gradient(92deg, {CYAN} 0%, {BLUE} 60%, {VIOLET} 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }}
  .hero-sub {{ color: {MUTED}; font-size: clamp(0.84rem, 1.4vw, 0.93rem); max-width: 900px; }}
  .chip-row {{ display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.55rem; }}
  .chip {{
    display: inline-block; padding: 0.22rem 0.62rem;
    border: 1px solid {BORDER}; border-radius: 999px; background: rgba(15,23,42,0.7);
    color: #bcd3ea; font-size: 0.74rem; font-weight: 500;
  }}
  .chip b {{ color: {CYAN}; font-weight: 600; }}

  /* Responsive KPI & Alert grids */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(195px, 100%), 1fr));
    gap: 0.75rem;
    margin: 0.7rem 0 0.4rem 0;
  }}
  .alert-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(240px, 100%), 1fr));
    gap: 0.75rem;
    margin-bottom: 0.5rem;
  }}

  /* KPI tiles */
  .kpi {{
    position: relative; background: linear-gradient(160deg, rgba(17,29,51,0.95), rgba(10,18,32,0.95));
    border: 1px solid {BORDER}; border-radius: 14px; padding: 0.95rem 1rem 0.85rem 1rem;
    box-shadow: 0 0 0 1px rgba(2,6,23,0.4) inset, 0 10px 30px rgba(2,6,23,0.55), 0 0 26px rgba(34,211,238,0.05);
    overflow: hidden; height: 100%;
  }}
  .kpi:before {{
    content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
    background: linear-gradient(90deg, transparent, {CYAN}, transparent);
    opacity: 0.55;
  }}
  .kpi-label {{
    font-size: 0.66rem; letter-spacing: 0.16em; text-transform: uppercase;
    color: {MUTED}; font-weight: 600;
  }}
  .kpi-value {{
    font-size: clamp(1.45rem, 2.4vw, 1.95rem); font-weight: 700; color: #f8fafc; line-height: 1.2;
    margin-top: 0.25rem; text-shadow: 0 0 22px rgba(34,211,238,0.35);
    font-variant-numeric: tabular-nums;
  }}
  .kpi-value span {{ font-size: 0.8rem; color: {MUTED}; font-weight: 500; text-shadow: none; }}
  .kpi-bar {{ height: 4px; border-radius: 4px; background: rgba(148,163,184,0.14); margin: 0.55rem 0 0.5rem 0; }}
  .kpi-bar i {{
    display: block; height: 100%; border-radius: 4px;
    background: linear-gradient(90deg, {BLUE}, {CYAN});
    box-shadow: 0 0 12px rgba(34,211,238,0.7);
  }}
  .kpi-bar.rose i {{ background: linear-gradient(90deg, #f43f5e, {ROSE}); box-shadow: 0 0 12px rgba(251,113,133,0.6); }}
  .kpi-bar.amber i {{ background: linear-gradient(90deg, #d97706, {AMBER}); box-shadow: 0 0 12px rgba(245,158,11,0.55); }}
  .kpi-foot {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; font-size: 0.72rem; color: {MUTED}; }}
  .pill {{
    padding: 0.1rem 0.45rem; border-radius: 999px; font-size: 0.66rem;
    font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;
  }}
  .pill.low {{ color: {GREEN}; background: rgba(52,211,153,0.12); border: 1px solid rgba(52,211,153,0.35); }}
  .pill.medium {{ color: {AMBER}; background: rgba(245,158,11,0.12); border: 1px solid rgba(245,158,11,0.35); }}
  .pill.high {{ color: {ROSE}; background: rgba(251,113,133,0.12); border: 1px solid rgba(251,113,133,0.35); }}
  .pill.good {{ color: {GREEN}; background: rgba(52,211,153,0.12); border: 1px solid rgba(52,211,153,0.35); }}
  .pill.bad {{ color: {ROSE}; background: rgba(251,113,133,0.12); border: 1px solid rgba(251,113,133,0.35); }}

  /* Panels / cards */
  div[data-testid="stVerticalBlockBorderWrapper"] > div {{
    border-radius: 14px;
  }}
  div[data-testid="stVerticalBlockBorderWrapper"] {{
    border: 1px solid {BORDER} !important;
    background: linear-gradient(165deg, rgba(15,23,42,0.88), rgba(9,15,27,0.9));
    box-shadow: 0 8px 26px rgba(2,6,23,0.5);
  }}
  .panel-title {{
    font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase;
    color: #cfe4f7; font-weight: 600; margin-bottom: 0.1rem;
  }}
  .panel-sub {{ font-size: 0.76rem; color: {MUTED}; margin-bottom: 0.35rem; }}

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] {{
    gap: 0.35rem;
    border-bottom: 1px solid rgba(148,163,184,0.14);
    overflow-x: auto;
    flex-wrap: nowrap;
    scrollbar-width: none;
  }}
  .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
  .stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    color: {MUTED};
    border: none !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    outline: none !important;
    padding: 0.55rem 0.95rem;
    font-size: 0.86rem;
    font-weight: 500;
    flex-shrink: 0;
    white-space: nowrap;
  }}
  .stTabs [data-baseweb="tab"]:hover,
  .stTabs [data-baseweb="tab"]:focus,
  .stTabs [data-baseweb="tab"]:focus-visible,
  .stTabs [data-baseweb="tab"]:active,
  .stTabs [data-baseweb="tab"] * {{
    background: transparent !important;
    box-shadow: none !important;
    outline: none !important;
  }}
  .stTabs [aria-selected="true"],
  .stTabs [aria-selected="true"]:hover,
  .stTabs [aria-selected="true"]:focus,
  .stTabs [aria-selected="true"]:focus-visible {{
    color: {CYAN} !important;
    background: transparent !important;
    box-shadow: none !important;
    outline: none !important;
    border-bottom: 2px solid {CYAN} !important;
  }}
  .stTabs [data-baseweb="tab-highlight"] {{
    background-color: {CYAN} !important;
  }}

  /* Sidebar widgets */
  section[data-testid="stSidebar"] label p {{ color: #c3d4e8 !important; font-size: 0.78rem !important; }}
  div[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {{ font-size: 0.82rem; }}
  .sidebar-brand {{ font-size: 0.68rem; letter-spacing: 0.22em; text-transform: uppercase; color: {CYAN}; font-weight: 700; }}
  .sidebar-name {{ font-size: 1.12rem; font-weight: 700; color: #f1f5f9; line-height: 1.2; }}
  .sidebar-note {{ font-size: 0.72rem; color: {MUTED}; line-height: 1.45; }}

  /* Alert cards */
  .alert {{
    display: flex; justify-content: space-between; align-items: flex-start; gap: 0.75rem;
    border: 1px solid rgba(251,113,133,0.28); border-left: 3px solid {ROSE};
    background: linear-gradient(100deg, rgba(251,113,133,0.08), rgba(15,23,42,0.5));
    border-radius: 10px; padding: 0.7rem 0.85rem; margin-bottom: 0.5rem;
    height: 100%;
  }}
  .alert.warn {{
    border-color: rgba(245,158,11,0.28); border-left-color: {AMBER};
    background: linear-gradient(100deg, rgba(245,158,11,0.07), rgba(15,23,42,0.5));
  }}
  .alert-body {{ min-width: 0; flex: 1; }}
  .alert-title {{ font-size: 0.86rem; font-weight: 650; color: #f1f5f9; overflow-wrap: anywhere; }}
  .alert-meta {{ font-size: 0.74rem; color: {MUTED}; margin-top: 0.15rem; }}
  .alert-num {{ flex-shrink: 0; font-size: 1.05rem; font-weight: 700; color: {ROSE}; font-variant-numeric: tabular-nums; }}
  .alert.warn .alert-num {{ color: {AMBER}; }}

  .insight {{
    border-left: 2px solid {CYAN}; background: rgba(34,211,238,0.05);
    padding: 0.55rem 0.8rem; border-radius: 0 8px 8px 0; font-size: 0.82rem; color: #cbd5e1;
  }}
  div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER}; border-radius: 10px; }}
  div[data-testid="stPlotlyChart"] {{ width: 100%; overflow: hidden; }}
  .footer-note {{ color: #64748b; font-size: 0.72rem; margin-top: 1.4rem; }}
  #MainMenu, [data-testid="stMainMenu"], footer {{ visibility: hidden; }}
  [data-testid="stAppDeployButton"],
  [data-testid="stToolbarActions"] {{ display: none !important; }}
  header[data-testid="stHeader"] {{ background: transparent; }}
  [data-testid="stExpandSidebarButton"] {{ color: {TEXT}; }}

  /* Keep Plotly updatemenu buttons dark and legible on active/hover */
  g.updatemenu-button rect.updatemenu-item-rect {{
    fill: rgba(15, 23, 42, 0.92) !important;
    stroke: rgba(34, 211, 238, 0.30) !important;
  }}
  g.updatemenu-button rect.updatemenu-item-rect[style*="244, 250, 255"],
  g.updatemenu-button rect.updatemenu-item-rect[style*="f4faff" i],
  g.updatemenu-button:hover rect.updatemenu-item-rect {{
    fill: rgba(14, 116, 144, 0.55) !important;
    stroke: {CYAN} !important;
  }}
  g.updatemenu-button text.updatemenu-item-text {{
    fill: #f1f5f9 !important;
  }}

  /* Stack multi-column panels on tablets, narrow desktop windows, and phones */
  @media (max-width: 1024px) {{
    div[data-testid="stHorizontalBlock"] {{
      flex-wrap: wrap !important;
      gap: 0.75rem !important;
    }}
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{
      flex: 1 1 100% !important;
      width: 100% !important;
      min-width: 100% !important;
    }}
  }}
  @media (max-width: 640px) {{
    .stTabs [data-baseweb="tab"] {{ padding: 0.45rem 0.7rem; font-size: 0.8rem; }}
    .kpi {{ padding: 0.8rem 0.85rem; }}
  }}
</style>
"""


def kpi_tile(
    label: str,
    value: str,
    unit: str = "",
    pct: float | None = None,
    tier: str | None = None,
    foot: str = "",
    accent: str = "cyan",
    good_high: bool = False,
) -> str:
    """Return one KPI card as HTML."""
    bar_cls = {"cyan": "", "rose": "rose", "amber": "amber"}.get(accent, "")
    width = max(0.0, min(100.0, pct if pct is not None else 0.0))
    if tier:
        t_low = tier.lower()
        pill_cls = {"high": "good", "low": "bad"}.get(t_low, t_low) if good_high else t_low
        tier_html = f'<span class="pill {pill_cls}">{tier}</span>'
    else:
        tier_html = ""
    unit_html = f"<span>{unit}</span>" if unit else ""
    bar = (
        f'<div class="kpi-bar {bar_cls}"><i style="width:{width:.1f}%"></i></div>'
        if pct is not None
        else '<div style="height:0.55rem"></div>'
    )
    return (
        f'<div class="kpi">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}{unit_html}</div>'
        f'{bar}'
        f'<div class="kpi-foot">{tier_html}<span>{foot}</span></div>'
        f'</div>'
    )


def panel_header(title: str, sub: str = "") -> str:
    """Small heading used inside bordered panels."""
    sub_html = f'<div class="panel-sub">{sub}</div>' if sub else ""
    return f'<div class="panel-title">{title}</div>{sub_html}'


def alert_card(title: str, meta: str, number: str, warn: bool = False) -> str:
    cls = "alert warn" if warn else "alert"
    return (
        f'<div class="{cls}">'
        f'<div class="alert-body">'
        f'<div class="alert-title">{title}</div>'
        f'<div class="alert-meta">{meta}</div>'
        f'</div>'
        f'<span class="alert-num">{number}</span>'
        f'</div>'
    )
