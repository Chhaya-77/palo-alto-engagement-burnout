"""Palo Alto Networks — Employee Engagement, Satisfaction & Burnout Diagnostic.

Run with:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import charts as C
from src import metrics as M
from src import theme as T
from src.data_prep import (
    DEPARTMENT_ORDER,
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

    dept_filter = st.multiselect(
        "Department",
        DEPARTMENT_ORDER,
        default=DEPARTMENT_ORDER,
        key="dept_filter",
    )
    role_options = sorted(
        df[df["Department"].isin(dept_filter)]["JobRole"].unique()
        if dept_filter
        else df["JobRole"].unique()
    )
    role_filter = st.multiselect("Job role", role_options, default=[], key="role_filter")
    overtime_filter = st.radio(
        "Overtime",
        ["All", "Overtime only", "No overtime"],
        index=0,
        key="ot_filter",
    )
    min_engagement = st.slider(
        "Minimum engagement score",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
        key="min_eng",
        help="Keep only employees at or above this Engagement Index.",
    )
    tenure_range = st.slider(
        "Years at company",
        min_value=0,
        max_value=40,
        value=(0, 40),
        key="tenure",
    )

    if st.button("Reset filters", width="stretch"):
        st.session_state["dept_filter"] = DEPARTMENT_ORDER
        st.session_state["role_filter"] = []
        st.session_state["ot_filter"] = "All"
        st.session_state["min_eng"] = 0
        st.session_state["tenure"] = (0, 40)
        st.rerun()

    st.markdown("---")
    st.markdown(
        f"""
        <div class="sidebar-note">
          <b style="color:#cfe4f7">Source</b><br/>
          Palo Alto Networks HR extract · 1,470 records · 31 fields<br/><br/>
          <b style="color:#cfe4f7">Scores</b><br/>
          Engagement = mean of 4 satisfaction items, rescaled to 0-100.<br/>
          Burnout = additive risk score (overtime + work-life balance + strain).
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
band_eng = "Low" if k["engagement"] < 40 else ("High" if k["engagement"] >= 70 else "Medium")
band_burn = "Low" if k["burnout"] < 40 else ("High" if k["burnout"] >= 70 else "Medium")
band_wlb = "Low" if k["wlb"] < 40 else ("High" if k["wlb"] >= 70 else "Medium")

st.markdown("<div style='height:0.7rem'></div>", unsafe_allow_html=True)
k1, k2, k3, k4, k5 = st.columns(5, gap="small")
with k1:
    st.markdown(
        T.kpi_tile(
            "Engagement index",
            fmt(k["engagement"]),
            "/100",
            pct=k["engagement"],
            tier=band_eng,
            foot=delta_line(k["engagement"], org["engagement"]),
        ),
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        T.kpi_tile(
            "Burnout risk score",
            fmt(k["burnout"]),
            "/100",
            pct=k["burnout"],
            tier="High",
            foot=f"{k['high_burnout_share']:.1f}% of group in High tier",
            accent="rose",
        ),
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        T.kpi_tile(
            "Work-life balance",
            fmt(k["wlb"]),
            "/100",
            pct=k["wlb"],
            tier=band_wlb,
            foot=f"{(view['WorkLifeBalance']<=2).mean()*100:.0f}% at WLB ≤ 2",
            accent="amber",
        ),
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        T.kpi_tile(
            "Satisfaction stability",
            fmt(k["stability"]),
            "/100",
            pct=k["stability"],
            tier=None,
            foot=f"{(view['StabilityScore']<40).mean()*100:.0f}% uneven experience",
        ),
        unsafe_allow_html=True,
    )
with k5:
    st.markdown(
        T.kpi_tile(
            "Workload stress",
            fmt(k["stress"]),
            "/100",
            pct=k["stress"],
            tier=None,
            foot=f"{k['overtime_share']:.0f}% working overtime",
            accent="rose",
        ),
        unsafe_allow_html=True,
    )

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
    left, right = st.columns([1, 1.35], gap="medium")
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
                <b>{band_eng} engagement.</b> Low &lt; 40 · Medium 40-70 · High ≥ 70.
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
    c3, c4 = st.columns([1.3, 1], gap="medium")
    with c3:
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
    with c4:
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
    b1, b2, b3 = st.columns(3, gap="medium")
    with b1:
        st.markdown(
            T.alert_card(
                "Employees in the High burnout tier",
                "Score ≥ 70. Every one of them works overtime.",
                f"{k['high_burnout_n']:,.0f}",
            ),
            unsafe_allow_html=True,
        )
    with b2:
        both = view[(view["OverTime"] == "Yes") & (view["WorkLifeBalance"] <= 2)]
        st.markdown(
            T.alert_card(
                "Overtime with work-life balance ≤ 2",
                "The rule that guarantees the High tier.",
                f"{len(both):,}",
                warn=True,
            ),
            unsafe_allow_html=True,
        )
    with b3:
        ot_mean = view[view["OverTime"] == "Yes"]["BurnoutScore"].mean()
        no_mean = view[view["OverTime"] == "No"]["BurnoutScore"].mean()
        st.markdown(
            T.alert_card(
                "Burnout gap: overtime vs not",
                f"{ot_mean:.0f} versus {no_mean:.0f} on the 0-100 scale.",
                f"+{ot_mean - no_mean:.0f}",
                warn=True,
            ),
            unsafe_allow_html=True,
        )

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
                               "Low ≤ 39 · Medium 40-69 · High ≥ 70"),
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
                "with overtime — if anything it is higher — while the 126 people working "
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
                           "Department → role → tier, sized by headcount"),
            unsafe_allow_html=True,
        )
        st.plotly_chart(C.dept_role_sunburst(view), width="stretch", theme=None,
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
            st.plotly_chart(
                C.career_lines(view, "TenureBand", ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"]),
                width="stretch", theme=None, config={"displayModeBar": False},
            )
    with t2:
        with st.container(border=True):
            st.markdown(
                T.panel_header("Role tenure",
                               "Years in the current role — the stagnation signal"),
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                C.career_lines(view, "RoleTenureBand", ["0-1 yrs", "2-3 yrs", "4-5 yrs", "6+ yrs"]),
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
            stagnant = view[view["YearsSinceLastPromotion"] >= 4]
            if len(stagnant):
                st.markdown(
                    f"""<div class="insight">
                    Employees 4+ years without a promotion: burnout
                    <b>{stagnant['BurnoutScore'].mean():.1f}</b> vs
                    <b>{view[view['YearsSinceLastPromotion'] < 4]['BurnoutScore'].mean():.1f}</b> for recently promoted peers
                    ({len(stagnant):,} people). Engagement barely moves — the cost shows up as
                    exhaustion, not disengagement.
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

    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            T.alert_card(
                "Low engagement alerts",
                "Engagement Index below 40 — start a check-in.",
                f"{len(low_eng):,}",
                warn=True,
            ),
            unsafe_allow_html=True,
        )
    with a2:
        st.markdown(
            T.alert_card(
                "High burnout alerts",
                "Burnout score ≥ 70 — reduce load now.",
                f"{len(high_burn):,}",
            ),
            unsafe_allow_html=True,
        )
    with a3:
        st.markdown(
            T.alert_card(
                "Dual-signal cases",
                "Disengaged and exhausted — highest priority.",
                f"{len(both_risk):,}",
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    st.markdown("#### Priority intervention areas")
    st.caption(
        "Roles ranked by exposure: share in the Low engagement band plus share in the High "
        "burnout tier. Higher is more urgent; headcount keeps small teams in perspective."
    )
    prio = (
        view.groupby("JobRole", observed=True)
        .agg(
            headcount=("EngagementIndex", "size"),
            low_engagement=("EngagementBand", lambda s: (s == "Low").mean() * 100),
            high_burnout=("BurnoutTier", lambda s: (s == "High").mean() * 100),
            engagement=("EngagementIndex", "mean"),
            attrition=("Attrition", "mean"),
        )
        .reset_index()
    )
    prio["exposure"] = prio["low_engagement"] + prio["high_burnout"]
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
                min_value=0, max_value=100, format="%.1f"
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
    w1, w2, w3 = st.columns(3, gap="medium")
    for i, (_, row) in enumerate(top.iterrows()):
        target = [w1, w2, w3][i % 3]
        with target:
            st.markdown(
                f"""<div class="alert" style="margin-bottom:0.45rem">
                <span class="alert-num" style="font-size:0.95rem">{row['Priority']:.0f}</span>
                <div class="alert-title">{row['RecordID']} · {row['JobRole']}</div>
                <div class="alert-meta">Engagement {row['EngagementIndex']:.0f} ·
                Burnout {row['BurnoutScore']:.0f} · {row['Driver']}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    export = watch[
        (watch["BurnoutTier"] == "High") | (watch["EngagementIndex"] < 40)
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
- **4+ years since promotion:** add a career-path conversation to the review cycle; burnout in
  this group runs above the company average even without overtime.
"""
        )
        st.caption(
            "Everything on this page is descriptive. Engagement and burnout are measured at a "
            "single point in time, so they inform prioritisation — they do not prove cause."
        )

st.markdown(
    f"""<div class="footer-note">
    Palo Alto Networks engagement diagnostic · {org['headcount']:,.0f} records ·
    built with Streamlit and Plotly · all scores recomputed live from the source extract.
    </div>""",
    unsafe_allow_html=True,
)
