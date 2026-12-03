"""Palo Alto Networks — Employee Engagement, Satisfaction & Burnout Diagnostic.

Run with:  streamlit run app.py
"""
from __future__ import annotations

import importlib
import os

import pandas as pd
import streamlit as st

from src import charts as C
from src import data_prep as D
from src import metrics as M
from src import theme as T


def _sync_module(mod, min_rev: int) -> None:
    path = getattr(mod, "__file__", None)
    mtime = os.path.getmtime(path) if path and os.path.exists(path) else None
    if getattr(mod, "_REV", 0) < min_rev or (
        mtime is not None and getattr(mod, "_LOADED_MTIME", mtime) != mtime
    ):
        importlib.reload(mod)
    if mtime is not None:
        mod._LOADED_MTIME = os.path.getmtime(path)


_sync_module(D, 2)
_sync_module(M, 2)
_sync_module(T, 3)
_sync_module(C, 12)
from src.data_prep import (
    DEPARTMENT_ORDER,
    ROLE_TENURE_LABELS,
    SATISFACTION_COLS,
    add_features,
    apply_filters,
    load_raw,
    validate,
)

st.set_page_config(
    page_title="PA Networks · Engagement & Burnout Diagnostic",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)

T.register_template()
st.markdown(T.CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def get_data() -> pd.DataFrame:
    return add_features(load_raw())


@st.cache_data(show_spinner=False)
def get_validation() -> pd.DataFrame:
    return validate(load_raw())


def fmt(value: float, digits: int = 1) -> str:
    return f"{value:,.{digits}f}"


def delta_line(value: float, baseline: float) -> str:
    diff = value - baseline
    arrow = "▲" if diff >= 0 else "▼"
    return f"{arrow} {abs(diff):.1f} vs org"


def reset_filters() -> None:
    """Bump widget key suffix so every filter remounts at its default."""
    rk = st.session_state.get("_filter_reset", 0)
    for prefix in ("dept_filter", "role_filter", "ot_filter", "min_eng", "tenure"):
        st.session_state.pop(f"{prefix}_{rk}", None)
    st.session_state["_filter_reset"] = rk + 1


df = get_data()
checks = get_validation()
org = M.kpis(df)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown(
        f"""
        <div class="sidebar-brand">People Analytics</div>
        <div class="sidebar-name">Palo Alto Networks<br/>Workforce Diagnostic</div>
        <div class="sidebar-note" style="margin-top:0.4rem">
          Engagement, satisfaction and burnout across {org['headcount']:,.0f} employees.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown('<div class="sidebar-brand">Filters</div>', unsafe_allow_html=True)

    rk = st.session_state.get("_filter_reset", 0)
    dept_filter = st.multiselect(
        "Department",
        DEPARTMENT_ORDER,
        default=DEPARTMENT_ORDER,
        key=f"dept_filter_{rk}",
    )
    role_options = sorted(
        df[df["Department"].isin(dept_filter)]["JobRole"].unique()
        if dept_filter
        else df["JobRole"].unique()
    )
    role_filter = st.multiselect("Job role", role_options, default=[], key=f"role_filter_{rk}")
    overtime_filter = st.radio(
        "Overtime",
        ["All", "Overtime only", "No overtime"],
        index=0,
        key=f"ot_filter_{rk}",
    )
    min_engagement = st.slider(
        "Minimum engagement score",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
        key=f"min_eng_{rk}",
        help="Keep only employees at or above this Engagement Index.",
    )
    tenure_range = st.slider(
        "Years at company",
        min_value=0,
        max_value=40,
        value=(0, 40),
        key=f"tenure_{rk}",
    )

    st.button("Reset filters", on_click=reset_filters, width="stretch")

    st.markdown("---")
    st.markdown(
        f"""
        <div class="sidebar-note">
          <b style="color:#cfe4f7">Source</b><br/>
          Palo Alto Networks HR extract · 1,470 records · 31 fields<br/><br/>
          <b style="color:#cfe4f7">Scores</b><br/>
          Engagement = mean of 4 satisfaction items, rescaled to 0-100.<br/>
          Burnout = 50 pts overtime + 50 pts low work-life balance.
        </div>
        """,
        unsafe_allow_html=True,
    )

roles_selected = [r for r in role_filter if r in role_options] if role_filter else []
view = apply_filters(
    df,
    departments=dept_filter,
    roles=roles_selected,
    overtime=overtime_filter,
    min_engagement=float(min_engagement),
    tenure=tenure_range,
)

# ------------------------------------------------------------------- header
st.markdown(
    f"""
    <div class="eyebrow">Workforce diagnostic · 2026 cycle</div>
    <div class="hero-title">Employee engagement, satisfaction<br/>
      <span class="accent">&amp; burnout risk</span></div>
    <div class="hero-sub">A live diagnostic across departments, roles and career stages —
      built to show where people are thriving, where they are running hot, and where a
      manager conversation should start.</div>
    <div class="chip-row">
      <span class="chip">Viewing <b>{len(view):,}</b> of {org['headcount']:,.0f} employees</span>
      <span class="chip">Departments <b>{len(dept_filter) or 3}</b></span>
      <span class="chip">High burnout <b>{int((view['BurnoutTier']=='High').sum()) if len(view) else 0}</b></span>
      <span class="chip">Attrition <b>{fmt(view['Attrition'].mean()*100 if len(view) else 0)}%</b></span>
    </div>
    """,
    unsafe_allow_html=True,
)

if view.empty:
    st.warning("No employees match these filters. Widen the department, role or tenure filters.")
    st.stop()

k = M.kpis(view)
band_eng = "Low" if k["engagement"] < 50 else ("High" if k["engagement"] >= 75 else "Medium")
band_wlb = "Low" if k["wlb"] < 50 else ("High" if k["wlb"] >= 75 else "Medium")

kpi_cards = "".join(
    [
        T.kpi_tile(
            "Engagement index",
            fmt(k["engagement"]),
            "/100",
            pct=k["engagement"],
            tier=band_eng,
            foot=delta_line(k["engagement"], org["engagement"]),
            good_high=True,
        ),
        T.kpi_tile(
            "Burnout risk score",
            fmt(k["burnout"]),
            "/100",
            pct=k["burnout"],
            tier=None,
            foot=f"{k['high_burnout_share']:.1f}% of group in High tier",
            accent="rose",
        ),
        T.kpi_tile(
            "Work-life balance",
            fmt(k["wlb"]),
            "/100",
            pct=k["wlb"],
            tier=band_wlb,
            foot=f"{(view['WorkLifeBalance']<=2).mean()*100:.0f}% at WLB ≤ 2",
            accent="amber",
            good_high=True,
        ),
        T.kpi_tile(
            "Satisfaction stability",
            fmt(k["stability"]),
            "/100",
            pct=k["stability"],
            tier=None,
            foot=f"{(view['StabilityScore']<40).mean()*100:.0f}% uneven experience",
        ),
        T.kpi_tile(
            "Workload stress",
            fmt(k["stress"]),
            "/100",
            pct=k["stress"],
            tier=None,
            foot=f"{k['overtime_share']:.0f}% working overtime",
            accent="rose",
        ),
    ]
)
st.markdown(f'<div class="kpi-grid">{kpi_cards}</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Engagement health overview",
        "Burnout risk dashboard",
        "Role & career stage",
        "Manager action panel",
    ]
)

# ===================================================== 1 · HEALTH OVERVIEW
with tab1:
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.25], gap="medium")
    with left:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Engagement Index", "Average of the four satisfaction items, rescaled 0-100"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.engagement_gauge(k["engagement"], band_eng),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
            st.markdown(
                f"""<div class="insight">
                <b>{band_eng} engagement.</b> Low &lt; 50 · Medium 50-75 · High ≥ 75.
                {(view['EngagementBand']=='Low').mean()*100:.1f}% of this group sits in the Low band
                and {(view['EngagementBand']=='High').mean()*100:.1f}% in the High band.
                </div>""",
                unsafe_allow_html=True,
            )
    with right:
        with st.container(border=True):
            st.markdown(
                T.panel_header(
                    "Four satisfaction dimensions",
                    "Mean item score (1-4) for this group versus the full organisation",
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.satisfaction_radar(M.satisfaction_summary(view), M.satisfaction_summary(df)),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
            st.caption(
                "The four items are statistically independent in this extract "
                "(pairwise r within ±0.03): read the shape, not only the mean."
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.6, 1], gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Engagement distribution", "How the score is spread inside this view"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.engagement_histogram(view),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
    with c2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Attrition context", "Descriptive only — not a causal claim"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.attrition_donut(view),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    att = M.attrition_context(view)
    a1, a2 = st.columns([1.15, 1.35], gap="medium")
    with a1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Stayed vs left scores", "Engagement, balance and burnout by outcome (contextual)"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.stayed_vs_left_bars(att["by_status"]),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
            if pd.notna(att["corr_engagement"]) and pd.notna(att["corr_burnout"]):
                st.caption(
                    f"Point-biserial r with attrition: {att['corr_engagement']:+.2f} (engagement) · "
                    f"{att['corr_burnout']:+.2f} (burnout). Descriptive only."
                )
            else:
                st.caption("Descriptive comparison within the current filtered view.")
    with a2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Engagement by department", "Dotted line is the organisation average"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.department_bars(view, org["engagement"]),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            T.panel_header("Satisfaction item detail", "% favourable = score of 3 or 4"),
            unsafe_allow_html=True,
        )
        sat = M.satisfaction_summary(view).copy()
        sat["item"] = sat["item"].str.replace(
            r"(?<!^)(?=[A-Z])", " ", regex=True
        ).str.capitalize()
        st.dataframe(
            sat.rename(
                columns={
                    "item": "Dimension",
                    "mean": "Mean (1-4)",
                    "favourable_pct": "% favourable",
                    "unfavourable_pct": "% unfavourable",
                }
            ),
            hide_index=True,
            width="stretch",
            column_config={
                "Mean (1-4)": st.column_config.NumberColumn(format="%.2f"),
                "% favourable": st.column_config.ProgressColumn(
                    min_value=0, max_value=100, format="%.1f%%"
                ),
                "% unfavourable": st.column_config.NumberColumn(format="%.1f%%"),
            },
        )
        st.caption(
            "Stability score averages 100 − spread across the four items; "
            f"{k['stability']:.0f}/100 here."
        )

    with st.expander("Data validation checks (run on every load)"):
        st.dataframe(checks, hide_index=True, width="stretch")
        st.caption(
            "Ordinal items are scored 1-4. The engagement index guards against missing "
            "values by median-imputing any absent item before rescaling; this extract has none."
        )

# ======================================================= 2 · BURNOUT RISK
with tab2:
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    both = view[(view["OverTime"] == "Yes") & (view["WorkLifeBalance"] <= 2)]
    ot_mean = view[view["OverTime"] == "Yes"]["BurnoutScore"].mean()
    no_mean = view[view["OverTime"] == "No"]["BurnoutScore"].mean()
    burnout_gap_meta = (
        f"{ot_mean:.0f} versus {no_mean:.0f} on the 0-100 scale."
        if pd.notna(ot_mean) and pd.notna(no_mean)
        else "Requires both overtime and non-overtime records."
    )
    burnout_gap_num = f"+{ot_mean - no_mean:.0f}" if pd.notna(ot_mean) and pd.notna(no_mean) else "—"
    burn_cards = "".join(
        [
            T.alert_card(
                "Employees in the High burnout tier",
                "Overtime and work-life balance ≤ 2. Both signals present.",
                f"{k['high_burnout_n']:,.0f}",
            ),
            T.alert_card(
                "Overtime with work-life balance ≤ 2",
                "The rule that guarantees the High tier.",
                f"{len(both):,}",
                warn=True,
            ),
            T.alert_card(
                "Burnout gap: overtime vs not",
                burnout_gap_meta,
                burnout_gap_num,
                warn=True,
            ),
        ]
    )
    st.markdown(f'<div class="alert-grid">{burn_cards}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    d1, d2 = st.columns([1, 1.7], gap="medium")
    with d1:
        with st.container(border=True):
            st.markdown(T.panel_header("Risk tier mix", "Share of this view in each tier"),
                        unsafe_allow_html=True)
            st.plotly_chart(C.tier_donut(view), width="stretch", theme=None,
                            config={"displayModeBar": False})
    with d2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Burnout score distribution",
                               "50 points overtime + 50 points recovery deficit; tiers follow the rule above"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(C.burnout_histogram(view), width="stretch", theme=None,
                            config={"displayModeBar": False})

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    h1, h2 = st.columns([1.55, 1], gap="medium")
    with h1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Overtime × work-life balance",
                               "Mean engagement in each cell; hover shows headcount"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.overtime_wlb_heatmap(M.overtime_wlb_matrix(view), M.overtime_wlb_counts(view)),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
            st.caption(
                "Cells read left-to-right from worst to best balance. Engagement barely moves "
                f"with overtime — if anything it is higher — while the {len(both):,} people working "
                "overtime at balance 1-2 carry the highest burnout scores in the extract."
            )
    with h2:
        with st.container(border=True):
            st.markdown(T.panel_header("Highest-risk segments", "Share in the High tier, by role"),
                        unsafe_allow_html=True)
            seg = M.burnout_segments(view).head(5)
            for _, row in seg.iterrows():
                st.markdown(
                    T.alert_card(
                        row["JobRole"],
                        f"{row['Department']} · {int(row['headcount'])} people · mean risk {row['mean_burnout']:.0f}",
                        f"{row['high']:.1f}%",
                    ),
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    w1, w2 = st.columns([1.3, 1], gap="medium")
    with w1:
        with st.container(border=True):
            st.markdown(
                T.panel_header(
                    "Travel frequency stress",
                    "Engagement, burnout risk and attrition across BusinessTravel",
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.travel_overtime_bars(view),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )
    with w2:
        with st.container(border=True):
            st.markdown(
                T.panel_header(
                    "Overtime vs non-overtime",
                    "Engagement, burnout risk and attrition by overtime status",
                ),
                unsafe_allow_html=True,
            )
            ot_tbl = (
                view.groupby("OverTime", observed=True)
                .agg(
                    headcount=("EngagementIndex", "size"),
                    engagement=("EngagementIndex", "mean"),
                    burnout=("BurnoutScore", "mean"),
                    attrition=("Attrition", "mean"),
                )
                .reindex(["Yes", "No"])
                .dropna(subset=["headcount"])
                .reset_index()
            )
            ot_tbl["attrition"] *= 100
            ot_tbl["OverTime"] = ot_tbl["OverTime"].map(
                {"Yes": "Overtime (Yes)", "No": "No overtime (No)"}
            )
            st.dataframe(
                ot_tbl.rename(
                    columns={
                        "OverTime": "Group",
                        "headcount": "Headcount",
                        "engagement": "Engagement",
                        "burnout": "Burnout risk",
                        "attrition": "Attrition %",
                    }
                ),
                hide_index=True,
                width="stretch",
                column_config={
                    "Engagement": st.column_config.ProgressColumn(
                        min_value=0, max_value=100, format="%.1f"
                    ),
                    "Burnout risk": st.column_config.ProgressColumn(
                        min_value=0, max_value=100, format="%.1f"
                    ),
                    "Attrition %": st.column_config.NumberColumn(format="%.1f%%"),
                },
            )
            st.caption(
                "Compare with commute distance in Role & career stage: overtime and frequent "
                "travel drive attrition even when engagement looks steady."
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            T.panel_header("Burnout tier mix by role",
                           "Stacked to 100% — the red slice is the priority"),
            unsafe_allow_html=True,
        )
        st.plotly_chart(C.tier_share_bars(view, "JobRole"), width="stretch", theme=None,
                        config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown(
            T.panel_header("Where risk concentrates",
                           "Headcount & share matrix across burnout tiers, ranked by High risk"),
            unsafe_allow_html=True,
        )
        st.plotly_chart(C.dept_role_risk_matrix(view), width="stretch", theme=None,
                        config={"displayModeBar": False})

# ================================================= 3 · ROLE & CAREER STAGE
with tab3:
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    r1, r2 = st.columns([1.05, 1], gap="medium")
    with r1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Engagement by job role",
                               "Dots vs the org average; stems show the gap"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(C.role_engagement_bars(view, org["engagement"]),
                            width="stretch", theme=None, config={"displayModeBar": False})
    with r2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Engagement by job level",
                               "Department bars animate as level rises"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(C.animated_level_bars(view), width="stretch", theme=None,
                            config={"displayModeBar": False})

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    t1, t2 = st.columns(2, gap="medium")
    with t1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Tenure vs engagement",
                               "Engagement and burnout across years at the company"),
                unsafe_allow_html=True,
            )
            st.altair_chart(
                C.tenure_area_line(view),
                width="stretch",
                theme=None,
            )
    with t2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Role tenure",
                               "Years in the current role — the stagnation signal"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.career_lines(view, "RoleTenureBand", ROLE_TENURE_LABELS),
                width="stretch", theme=None, config={"displayModeBar": False},
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    p1, p2 = st.columns(2, gap="medium")
    with p1:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Promotion stagnation",
                               "Engagement line vs burnout bars by years since last promotion"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(C.promotion_gap(view), width="stretch", theme=None,
                            config={"displayModeBar": False})
            stagnant = view[view["YearsSinceLastPromotion"] >= 6]
            recent = view[view["YearsSinceLastPromotion"] < 6]
            if len(stagnant):
                eng_recent = f"{recent['EngagementIndex'].mean():.1f}" if len(recent) else "—"
                attr_recent = f"{recent['Attrition'].mean()*100:.1f}%" if len(recent) else "—"
                st.markdown(
                    f"""<div class="insight">
                    Employees 6+ years since last promotion ({len(stagnant):,} people):
                    engagement <b>{stagnant['EngagementIndex'].mean():.1f}</b> vs
                    <b>{eng_recent}</b> (&lt;6 yrs), burnout
                    <b>{stagnant['BurnoutScore'].mean():.1f}</b>, and attrition
                    <b>{stagnant['Attrition'].mean()*100:.1f}%</b> vs <b>{attr_recent}</b>.
                    Long promotion gaps show up as late-stage disengagement and attrition rebound.
                    </div>""",
                    unsafe_allow_html=True,
                )
    with p2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Commute and workload",
                               "Engagement holds; burnout rises with distance"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(C.commute_bars(view), width="stretch", theme=None,
                            config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown(
            T.panel_header("Role stage scoreboard",
                           "Engagement, burnout and attrition by role tenure"),
            unsafe_allow_html=True,
        )
        table = M.career_table(view, "RoleTenureBand").copy()
        table["attrition"] *= 100
        st.dataframe(
            table.rename(
                columns={
                    "RoleTenureBand": "Years in role",
                    "engagement": "Engagement",
                    "burnout": "Burnout risk",
                    "attrition": "Attrition %",
                    "headcount": "Headcount",
                }
            ),
            hide_index=True,
            width="stretch",
            column_config={
                "Engagement": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
                "Burnout risk": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
                "Attrition %": st.column_config.NumberColumn(format="%.1f%%"),
            },
        )

# ==================================================== 4 · MANAGER ACTION
with tab4:
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    low_eng = view[view["EngagementBand"] == "Low"]
    high_burn = view[view["BurnoutTier"] == "High"]
    both_risk = view[(view["EngagementBand"] == "Low") & (view["BurnoutTier"] == "High")]

    action_cards = "".join(
        [
            T.alert_card(
                "Low engagement alerts",
                "Engagement Index below 50 — start a check-in.",
                f"{len(low_eng):,}",
                warn=True,
            ),
            T.alert_card(
                "High burnout alerts",
                "High burnout tier — overtime plus poor work-life balance.",
                f"{len(high_burn):,}",
            ),
            T.alert_card(
                "Dual-signal cases",
                "Disengaged and exhausted — highest priority.",
                f"{len(both_risk):,}",
            ),
        ]
    )
    st.markdown(f'<div class="alert-grid">{action_cards}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    st.markdown("#### Priority intervention areas")
    st.caption(
        "Roles ranked by exposure: unique share of employees in Low engagement or High "
        "burnout (0-100%). Higher is more urgent; headcount keeps small teams in perspective."
    )
    prio_work = view.assign(
        _exposed=(view["EngagementBand"] == "Low") | (view["BurnoutTier"] == "High")
    )
    prio = (
        prio_work.groupby("JobRole", observed=True)
        .agg(
            headcount=("EngagementIndex", "size"),
            low_engagement=("EngagementBand", lambda s: (s == "Low").mean() * 100),
            high_burnout=("BurnoutTier", lambda s: (s == "High").mean() * 100),
            exposure=("_exposed", lambda s: s.mean() * 100),
            engagement=("EngagementIndex", "mean"),
            attrition=("Attrition", "mean"),
        )
        .reset_index()
    )
    prio["attrition"] *= 100
    prio = prio.sort_values("exposure", ascending=False)
    st.dataframe(
        prio.rename(
            columns={
                "JobRole": "Job role",
                "headcount": "Headcount",
                "low_engagement": "Low engagement %",
                "high_burnout": "High burnout %",
                "engagement": "Engagement",
                "attrition": "Attrition %",
                "exposure": "Exposure",
            }
        ),
        hide_index=True,
        width="stretch",
        column_config={
            "Low engagement %": st.column_config.NumberColumn(format="%.1f%%"),
            "High burnout %": st.column_config.NumberColumn(format="%.1f%%"),
            "Attrition %": st.column_config.NumberColumn(format="%.1f%%"),
            "Engagement": st.column_config.NumberColumn(format="%.1f"),
            "Exposure": st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%.1f%%"
            ),
        },
    )

    st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)
    watch = M.watchlist(view)
    st.markdown("#### Manager watchlist")
    st.caption(
        "Top 12 by priority (45% low engagement + 55% burnout). Record IDs are row-derived "
        "labels, not HR identifiers; join back to the source extract by row order."
    )
    top = watch.head(12)
    watch_cards = "".join(
        T.alert_card(
            f"{row['RecordID']} · {row['JobRole']}",
            f"Engagement {row['EngagementIndex']:.0f} · Burnout {row['BurnoutScore']:.0f} · {row['Driver']}",
            f"{row['Priority']:.0f}",
        )
        for _, row in top.iterrows()
    )
    st.markdown(f'<div class="alert-grid">{watch_cards}</div>', unsafe_allow_html=True)

    export = watch[
        (watch["BurnoutTier"] == "High") | (watch["EngagementIndex"] < 50)
    ].copy()
    st.download_button(
        "Download watchlist CSV",
        data=export.to_csv(index=False).encode("utf-8-sig"),
        file_name="palo_alto_manager_watchlist.csv",
        mime="text/csv",
        width="stretch",
    )

    with st.container(border=True):
        st.markdown(
            T.panel_header("The 90-day play", "What each alert type calls for"),
            unsafe_allow_html=True,
        )
        st.markdown(
            """
- **High burnout + overtime:** cap overtime, rebalance the on-call or coverage rota, and
  confirm the work-life boundary in writing. This is the only lever that moves the score fast.
- **Low engagement, no burnout:** diagnose *which* item is low. Low environment satisfaction
  calls for a team-level fix; low job satisfaction usually calls for a role or scope conversation.
- **Dual-signal cases:** a structured stay interview within two weeks, with a named owner and
  a follow-up date. These are the employees most likely to leave next quarter.
- **6+ years since promotion:** add a career-path and scope conversation to the review cycle;
  engagement declines and attrition rebounds in this late-stagnation cohort.
"""
        )
        st.caption(
            "Everything on this page is descriptive. Engagement and burnout are measured at a "
            "single point in time, so they inform prioritisation — they do not prove cause."
        )

st.markdown(
    f"""<div class="footer-note">
    Palo Alto Networks engagement diagnostic · {org['headcount']:,.0f} records ·
    built with Streamlit, Plotly and Altair · all scores recomputed live from the source extract.
    </div>""",
    unsafe_allow_html=True,
)
