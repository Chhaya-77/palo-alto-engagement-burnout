"""Chart builders (Plotly graph_objects + Altair)."""
from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from . import theme as T
from .data_prep import SATISFACTION_LABELS

_REV = 9


# --------------------------------------------------------------- helpers
def _glow(fig: go.Figure, x, y, color: str, width: float = 3.0) -> None:
    """Add a soft halo under a line so it reads as neon."""
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            line=dict(color=color, width=width * 3.4),
            opacity=0.16,
            hoverinfo="skip",
            showlegend=False,
        )
    )


def _empty(message: str = "No records match the current filters") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=T.MUTED, size=13),
    )
    fig.update_layout(
        xaxis=dict(visible=False), yaxis=dict(visible=False), height=280,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


# ------------------------------------------------------------- gauges
def engagement_gauge(value: float, band: str) -> go.Figure:
    """Radial gauge for the Engagement Index (cyan arc, band shown separately)."""
    color = T.CYAN
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(value, 1),
            number=dict(suffix="", font=dict(size=34, color="#f8fafc", family=T.FONT)),
            gauge=dict(
                axis=dict(
                    range=[0, 100],
                    tickwidth=0,
                    tickcolor=T.MUTED,
                    tickfont=dict(color=T.MUTED, size=10),
                    tickvals=[0, 25, 50, 75, 100],
                ),
                bar=dict(color=color, thickness=0.28),
                bgcolor="rgba(148,163,184,0.06)",
                borderwidth=0,
                steps=[
                    dict(range=[0, 50], color="rgba(52,211,153,0.05)"),
                    dict(range=[50, 75], color="rgba(245,158,11,0.05)"),
                    dict(range=[75, 100], color="rgba(251,113,133,0.05)"),
                ],
                threshold=dict(
                    line=dict(color="#e2e8f0", width=2),
                    thickness=0.85,
                    value=value,
                ),
            ),
            domain=dict(x=[0.04, 0.96], y=[0.04, 0.96]),
        )
    )
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=20, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


# ------------------------------------------------------------- radar
RADAR_LABELS = {
    "JobInvolvement": "Job<br>involvement",
    "JobSatisfaction": "Job<br>satisfaction",
    "EnvironmentSatisfaction": "Environment<br>satisfaction",
    "RelationshipSatisfaction": "Relationship<br>satisfaction",
}


def satisfaction_radar(sat_df: pd.DataFrame, org_df: pd.DataFrame | None = None) -> go.Figure:
    """Radar of the four satisfaction dimensions (current vs org baseline)."""
    org_map = (
        dict(zip(org_df["item"], org_df["mean"])) if org_df is not None else {}
    )
    is_filtered = any(
        abs(float(row["mean"]) - float(org_map.get(row["item"], row["mean"]))) >= 0.01
        for _, row in sat_df.iterrows()
    )
    cats = []
    for _, row in sat_df.iterrows():
        lbl = RADAR_LABELS.get(row["item"], SATISFACTION_LABELS[row["item"]])
        if is_filtered and row["item"] in org_map:
            detail = (
                f"<b style='color:#22d3ee'>{row['mean']:.2f}</b>"
                f" <span style='color:#94a3b8'>(org {org_map[row['item']]:.2f})</span>"
            )
        else:
            detail = (
                f"<b style='color:#22d3ee'>{row['mean']:.2f}</b>"
                f" <span style='color:#8fa3bf'>({row['favourable_pct']:.0f}% fav)</span>"
            )
        cats.append(f"{lbl}<br>{detail}")
    values = sat_df["mean"].tolist()
    fig = go.Figure()
    if org_df is not None:
        org_vals = org_df["mean"].tolist()
        fig.add_trace(
            go.Scatterpolar(
                r=org_vals + [org_vals[0]],
                theta=cats + [cats[0]],
                mode="lines+markers",
                line=dict(color="rgba(226,232,240,0.65)", width=1.8, dash="dot"),
                marker=dict(size=4, color="rgba(226,232,240,0.75)"),
                name="Organisation",
                customdata=org_vals + [org_vals[0]],
                hovertemplate="%{theta}<br>Org mean %{customdata:.2f} / 4<extra></extra>",
            )
        )
    fig.add_trace(
        go.Scatterpolar(
            r=values + [values[0]],
            theta=cats + [cats[0]],
            mode="lines+markers",
            line=dict(color=T.CYAN, width=2.8),
            marker=dict(size=8, color=T.CYAN, line=dict(color="#0b1220", width=2)),
            fill="toself",
            fillcolor="rgba(34,211,238,0.18)",
            name="Filtered group",
            hovertemplate="%{theta}<br>Mean %{r:.2f} / 4<extra></extra>",
        )
    )
    fig.update_layout(
        height=295,
        polar=dict(
            bgcolor="rgba(15,23,42,0.35)",
            domain=dict(x=[0.16, 0.84], y=[0.06, 0.80]),
            radialaxis=dict(
                range=[1, 4],
                tickvals=[1, 2, 3, 4],
                angle=45,
                tickangle=45,
                tickfont=dict(color=T.MUTED, size=9),
                gridcolor="rgba(148,163,184,0.14)",
                linecolor="rgba(148,163,184,0.2)",
            ),
            angularaxis=dict(
                tickfont=dict(color="#e2e8f0", size=10),
                gridcolor="rgba(148,163,184,0.12)",
                linecolor="rgba(148,163,184,0.2)",
            ),
        ),
        margin=dict(l=54, r=54, t=42, b=30),
        showlegend=True,
        legend=dict(orientation="h", y=1.14, x=0.0, xanchor="left"),
    )
    return fig


# ---------------------------------------------------------- distributions
def engagement_histogram(df: pd.DataFrame) -> go.Figure:
    """Engagement distribution with band thresholds and counts drawn on top."""
    vals = df["EngagementIndex"]
    edges = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100.01]
    counts, _ = np.histogram(vals, bins=edges)
    centers = [5 + 10 * i for i in range(10)]
    bin_labels = [f"{i * 10}–{(i + 1) * 10}" for i in range(10)]
    max_y = int(counts.max()) if len(counts) else 10
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=centers,
            y=counts,
            width=9.2,
            marker=dict(
                color="rgba(34,211,238,0.62)",
                line=dict(color="rgba(165,243,252,0.55)", width=0.6),
            ),
            text=[str(int(c)) if c > 0 else "" for c in counts],
            textposition="outside",
            textfont=dict(color=T.MUTED, size=9),
            customdata=bin_labels,
            hovertemplate="Score %{customdata}<br>%{y} employees<extra></extra>",
            name="Employees",
        )
    )
    for cut in (50, 75):
        fig.add_vline(
            x=cut,
            line=dict(color="rgba(226,232,240,0.45)", width=1, dash="dash"),
        )
    mean_val = float(vals.mean()) if len(df) else 0.0
    fig.add_vline(
        x=mean_val,
        line=dict(color=T.CYAN, width=1.4, dash="dot"),
    )
    fig.add_annotation(
        x=mean_val,
        y=0.94,
        yref="paper",
        xshift=-6 if mean_val > 80 else 6,
        xanchor="right" if mean_val > 80 else "left",
        text=f"mean {mean_val:.1f}",
        showarrow=False,
        font=dict(color="#a5f3fc", size=10),
    )
    low_pct = float((df["EngagementBand"] == "Low").mean() * 100) if len(df) else 0.0
    med_pct = float((df["EngagementBand"] == "Medium").mean() * 100) if len(df) else 0.0
    high_pct = float((df["EngagementBand"] == "High").mean() * 100) if len(df) else 0.0
    fig.add_annotation(x=25, y=1.08, yref="paper", text=f"LOW ({low_pct:.0f}%)",
                       showarrow=False, font=dict(color=T.GREEN, size=9))
    fig.add_annotation(x=62.5, y=1.08, yref="paper", text=f"MEDIUM ({med_pct:.0f}%)",
                       showarrow=False, font=dict(color=T.AMBER, size=9))
    fig.add_annotation(x=87.5, y=1.08, yref="paper", text=f"HIGH ({high_pct:.0f}%)",
                       showarrow=False, font=dict(color=T.ROSE, size=9))
    fig.update_layout(
        height=305,
        bargap=0.06,
        xaxis=dict(title="Engagement Index (0-100)", range=[0, 100]),
        yaxis=dict(title="Employees", range=[0, max(10, int(max_y * 1.26))]),
        showlegend=False,
        margin=dict(l=10, r=10, t=42, b=10),
    )
    return fig


def burnout_histogram(df: pd.DataFrame) -> go.Figure:
    """Burnout score distribution coloured by tier with total counts per score."""
    work = df.copy()
    work["_score"] = work["BurnoutScore"].round(1)
    scores = sorted(work["_score"].unique())
    labels = [f"{s:.0f}" for s in scores]
    totals = work.groupby("_score").size().reindex(scores, fill_value=0)
    fig = go.Figure()
    for tier in ["Low", "Medium", "High"]:
        sub = work[work["BurnoutTier"] == tier]
        counts = sub.groupby("_score").size().reindex(scores, fill_value=0)
        fig.add_trace(
            go.Bar(
                x=labels,
                y=counts.values,
                name=tier,
                marker=dict(color=T.TIER_COLORS[tier], opacity=0.88,
                            line=dict(color="#0b1220", width=0.8)),
                text=[f"{int(v)}" if v > 0 else "" for v in counts.values],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#0b1220", size=9),
                hovertemplate="Score %{x}<br>%{y} employees<extra>" + tier + "</extra>",
            )
        )
    for lbl, tot in zip(labels, totals.values):
        if tot > 0:
            fig.add_annotation(
                x=lbl, y=int(tot), yshift=9,
                text=f"{int(tot):,}", showarrow=False,
                font=dict(color=T.MUTED, size=9),
            )
    max_tot = int(totals.max()) if len(totals) else 10
    fig.update_layout(
        barmode="stack",
        height=285,
        xaxis=dict(title="Burnout Risk Score (0-100)"),
        yaxis=dict(title="Employees", range=[0, max_tot * 1.15]),
        margin=dict(l=10, r=10, t=36, b=10),
    )
    return fig


def attrition_donut(df: pd.DataFrame) -> go.Figure:
    """Headcount split of stayed vs left."""
    counts = df["AttritionLabel"].value_counts().reindex(["Stayed", "Left"]).fillna(0)
    fig = go.Figure(
        go.Pie(
            labels=counts.index,
            values=counts.values,
            hole=0.60,
            marker=dict(
                colors=["rgba(34,211,238,0.85)", "rgba(251,113,133,0.9)"],
                line=dict(color="#0b1220", width=2),
            ),
            texttemplate="<b>%{label}</b><br>%{value:,} (%{percent})",
            insidetextorientation="horizontal",
            insidetextfont=dict(color="#0b1220", size=10),
            outsidetextfont=dict(color=T.TEXT, size=10),
            hovertemplate="%{label}: %{value:,} employees (%{percent})<extra></extra>",
            sort=False,
            direction="clockwise",
        )
    )
    rate = df["Attrition"].mean() * 100 if len(df) else 0
    left_n = int(counts.get("Left", 0))
    total_n = int(len(df))
    fig.add_annotation(
        text=(
            f"<b>{rate:.1f}%</b><br>"
            f"<span style='font-size:10px;color:#8fa3bf'>{left_n:,} of {total_n:,} left</span>"
        ),
        x=0.5, y=0.5, showarrow=False, font=dict(color="#f8fafc", size=20),
    )
    fig.update_layout(
        height=285,
        margin=dict(l=12, r=12, t=40, b=28),
        legend=dict(orientation="h", y=1.14, x=0.5, xanchor="center"),
    )
    return fig


# ------------------------------------------------------------- bars
def department_bars(df: pd.DataFrame, org_mean: float) -> go.Figure:
    """Engagement by department with the org benchmark."""
    grp = (
        df.groupby("Department", observed=True)
        .agg(engagement=("EngagementIndex", "mean"), n=("EngagementIndex", "size"))
        .reset_index()
    )
    fig = go.Figure(
        go.Bar(
            x=grp["engagement"],
            y=grp["Department"],
            orientation="h",
            marker=dict(
                color=grp["engagement"],
                colorscale=[[0, "#0e7490"], [0.5, T.CYAN], [1, "#a5f3fc"]],
                showscale=False,
                line=dict(color="rgba(165,243,252,0.35)", width=0.8),
            ),
            text=[f"{v:.1f}  (n={int(n):,})" for v, n in zip(grp["engagement"], grp["n"])],
            textposition="outside",
            textfont=dict(color="#e2e8f0", size=11),
            customdata=grp["n"],
            hovertemplate="<b>%{y}</b><br>Engagement %{x:.1f}<br>n = %{customdata}<extra></extra>",
        )
    )
    fig.add_vline(
        x=org_mean,
        line=dict(color="rgba(226,232,240,0.55)", width=1.2, dash="dot"),
        annotation_text=f"org {org_mean:.1f}",
        annotation_font=dict(color=T.MUTED, size=9),
    )
    max_bar = max(float(grp["engagement"].max()) if len(grp) else 0.0, float(org_mean))
    x_hi = 75.0 if max_bar <= 62.0 else min(115.0, float(int((max_bar + 18) // 5 * 5)))
    fig.update_layout(
        height=260,
        xaxis=dict(range=[0, x_hi], title="Engagement Index"),
        yaxis=dict(title=""),
        showlegend=False,
        margin=dict(l=10, r=24, t=24, b=10),
    )
    return fig


def role_engagement_bars(df: pd.DataFrame, org_mean: float) -> go.Figure:
    """Dumbbell: each role's engagement against the organisation average.

    A dot plot is used instead of bars because the axis is zoomed to the
    52-61 range where the real differences live; bars would imply a zero
    baseline that the chart does not show.
    """
    grp = (
        df.groupby("JobRole", observed=True)
        .agg(engagement=("EngagementIndex", "mean"), n=("EngagementIndex", "size"))
        .reset_index()
        .sort_values("engagement")
    )
    fig = go.Figure()

    def stems(sub: pd.DataFrame, color: str) -> None:
        xs, ys = [], []
        for _, row in sub.iterrows():
            xs += [org_mean, row["engagement"], None]
            ys += [row["JobRole"], row["JobRole"], None]
        fig.add_trace(
            go.Scatter(
                x=xs, y=ys, mode="lines", line=dict(color=color, width=2),
                hoverinfo="skip", showlegend=False, opacity=0.55,
            )
        )

    below = grp[grp["engagement"] < org_mean]
    above = grp[grp["engagement"] >= org_mean]
    stems(below, T.ROSE)
    stems(above, T.CYAN)

    for sub, color, name in [(below, T.ROSE, "Below average"), (above, T.CYAN, "At/above average")]:
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["engagement"],
                y=sub["JobRole"],
                mode="markers+text",
                name=name,
                marker=dict(
                    size=np.clip(sub["n"] ** 0.5, 7, 18),
                    color=color,
                    line=dict(color="#0b1220", width=1.5),
                ),
                text=[f"{v:.1f}" for v in sub["engagement"]],
                textposition="middle right",
                textfont=dict(color="#e2e8f0", size=10),
                customdata=np.stack([sub["n"], sub["engagement"] - org_mean], axis=1),
                hovertemplate=(
                    "<b>%{y}</b><br>Engagement %{x:.1f} · n=%{customdata[0]}"
                    "<br>Gap %{customdata[1]:+.1f} pts<extra></extra>"
                ),
            )
        )

    fig.add_vline(
        x=org_mean,
        line=dict(color="rgba(226,232,240,0.55)", width=1.2, dash="dot"),
        annotation_text=f"org {org_mean:.1f}",
        annotation_font=dict(color=T.MUTED, size=9),
        annotation_position="top",
    )
    lo = float(grp["engagement"].min()) - 1.5
    hi = float(grp["engagement"].max()) + 1.8
    fig.update_layout(
        height=390,
        xaxis=dict(range=[lo, hi], title="Engagement Index (axis zoomed)"),
        yaxis=dict(title=""),
        showlegend=False,
        margin=dict(l=10, r=20, t=26, b=10),
    )
    return fig


def tier_share_bars(df: pd.DataFrame, column: str) -> go.Figure:
    """100% stacked bars: burnout tier share within each segment."""
    ct = pd.crosstab(df[column], df["BurnoutTier"], normalize="index") * 100
    ct = ct.reindex(columns=["Low", "Medium", "High"], fill_value=0)
    ct["_total"] = ct.sum(axis=1)
    ct = ct.sort_values("High")
    fig = go.Figure()
    for tier in ["Low", "Medium", "High"]:
        fig.add_trace(
            go.Bar(
                x=ct[tier],
                y=ct.index.astype(str),
                orientation="h",
                name=tier,
                marker=dict(color=T.TIER_COLORS[tier], line=dict(color="#0b1220", width=1)),
                text=[f"{v:.0f}%" if v >= 7 else "" for v in ct[tier]],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#0b1220", size=10),
                hovertemplate="%{y}<br>" + tier + " %{x:.1f}%<extra></extra>",
            )
        )
    fig.update_layout(
        barmode="stack",
        height=340,
        xaxis=dict(title="Share of employees (%)", range=[0, 100]),
        yaxis=dict(title=""),
        legend=dict(orientation="h", y=1.08),
        margin=dict(l=10, r=10, t=34, b=10),
    )
    return fig


def commute_bars(df: pd.DataFrame) -> go.Figure:
    """Engagement and burnout across commute bands (grouped bars)."""
    grp = (
        df.groupby("CommuteBand", observed=True)
        .agg(engagement=("EngagementIndex", "mean"), burnout=("BurnoutScore", "mean"),
             n=("EngagementIndex", "size"))
        .reset_index()
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=grp["CommuteBand"].astype(str),
            y=grp["engagement"],
            name="Engagement",
            marker=dict(color="rgba(34,211,238,0.8)"),
            text=[f"{v:.1f}" for v in grp["engagement"]],
            textposition="outside",
            textfont=dict(color="#a5f3fc", size=10),
            hovertemplate="%{x}<br>Engagement %{y:.1f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=grp["CommuteBand"].astype(str),
            y=grp["burnout"],
            name="Burnout risk",
            marker=dict(color="rgba(251,113,133,0.72)"),
            text=[f"{v:.1f}" for v in grp["burnout"]],
            textposition="outside",
            textfont=dict(color=T.ROSE, size=10),
            hovertemplate="%{x}<br>Burnout %{y:.1f}<extra></extra>",
        )
    )
    fig.update_layout(
        barmode="group",
        height=280,
        yaxis=dict(title="Score (0-100)", range=[0, 100]),
        xaxis=dict(title="Commute distance"),
        margin=dict(l=10, r=10, t=30, b=10),
    )
    return fig


# --------------------------------------------------------------- heatmap
def overtime_wlb_heatmap(matrix: pd.DataFrame, counts: pd.DataFrame) -> go.Figure:
    """Heatmap of mean engagement across overtime x work-life balance."""
    z = matrix.values.astype(float)
    x_labels = ["1 · Bad", "2 · Good", "3 · Better", "4 · Best"]
    y_labels = ["No overtime", "Overtime"]
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=x_labels,
            y=y_labels,
            colorscale=T.SEQ_CYAN,
            zmin=45,
            zmax=70,
            hovertemplate="%{y} · WLB %{x}<br>Mean engagement %{z:.1f}<extra></extra>",
            colorbar=dict(
                title=dict(
                    text="Engagement",
                    side="right",
                    font=dict(color=T.MUTED, size=10),
                ),
                tickfont=dict(color=T.MUTED, size=9),
                outlinewidth=0,
                thickness=10,
                len=0.92,
            ),
            xgap=3,
            ygap=3,
        )
    )
    for i, y_lbl in enumerate(y_labels):
        for j, x_lbl in enumerate(x_labels):
            v = z[i, j]
            if pd.isna(v):
                continue
            n = int(counts.iloc[i, j])
            txt_color = "#0b1220" if v >= 63.0 else "#e2e8f0"
            fig.add_annotation(
                x=x_lbl,
                y=y_lbl,
                text=f"<b>{v:.1f}</b><br><span style='font-size:9px'>{n} people</span>",
                showarrow=False,
                font=dict(size=11, color=txt_color),
            )
    fig.update_layout(
        height=300,
        xaxis=dict(title="Work-life balance level", side="bottom"),
        yaxis=dict(title=""),
        margin=dict(l=82, r=44, t=20, b=12),
    )
    return fig


# ---------------------------------------------------------------- scatter
def burnout_scatter(df: pd.DataFrame) -> go.Figure:
    """Hover-detail scatter: engagement vs burnout, bubble = income."""
    sample = df if len(df) <= 1500 else df.sample(1500, random_state=7)
    fig = go.Figure()
    for tier in ["Low", "Medium", "High"]:
        sub = sample[sample["BurnoutTier"] == tier]
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["EngagementIndex"],
                y=sub["BurnoutScore"],
                mode="markers",
                name=tier + " risk",
                marker=dict(
                    size=np.clip(sub["MonthlyIncome"] / 900, 4, 16),
                    color=T.TIER_COLORS[tier],
                    opacity=0.62,
                    line=dict(color="rgba(11,18,32,0.9)", width=0.6),
                ),
                customdata=np.stack(
                    [
                        sub["RecordID"],
                        sub["JobRole"],
                        sub["Department"],
                        sub["MonthlyIncome"],
                        sub["YearsAtCompany"],
                    ],
                    axis=1,
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}"
                    "<br>Engagement %{x:.1f} · Burnout %{y:.0f}"
                    "<br>Income $%{customdata[3]:,} · Tenure %{customdata[4]} yrs<extra></extra>"
                ),
            )
        )
    fig.add_vrect(
        x0=0, x1=40, fillcolor="rgba(251,113,133,0.04)", line_width=0,
    )
    fig.add_hline(y=70, line=dict(color="rgba(251,113,133,0.35)", width=1, dash="dash"))
    fig.update_layout(
        height=380,
        xaxis=dict(title="Engagement Index", range=[0, 102]),
        yaxis=dict(title="Burnout risk score", range=[0, 102]),
        margin=dict(l=10, r=10, t=34, b=10),
    )
    return fig


# --------------------------------------------------------------- sunburst
def dept_role_sunburst(df: pd.DataFrame) -> go.Figure:
    """Dept > Role > burnout tier, sized by headcount."""
    d = (
        df.groupby(["Department", "JobRole", "BurnoutTier"], observed=True)
        .size()
        .reset_index(name="n")
    )
    ids, labels, parents, values, colors = [], [], [], [], []
    for dept in d["Department"].unique():
        ids.append(dept)
        labels.append(dept)
        parents.append("")
        values.append(int(d[d["Department"] == dept]["n"].sum()))
        colors.append("rgba(30,64,110,0.9)")
    for _, row in d.iterrows():
        role_id = f"{row['Department']} · {row['JobRole']}"
        if role_id not in ids:
            ids.append(role_id)
            labels.append(row["JobRole"])
            parents.append(row["Department"])
            values.append(int(d[(d["Department"] == row["Department"]) &
                                (d["JobRole"] == row["JobRole"])]["n"].sum()))
            colors.append("rgba(14,116,144,0.85)")
        ids.append(f"{role_id} · {row['BurnoutTier']}")
        labels.append(row["BurnoutTier"])
        parents.append(role_id)
        values.append(int(row["n"]))
        colors.append(T.TIER_COLORS[row["BurnoutTier"]])
    fig = go.Figure(
        go.Sunburst(
            ids=ids,
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(colors=colors, line=dict(color="#0b1220", width=1.5)),
            textfont=dict(color="#e2e8f0", size=10),
            textinfo="label+value",
            insidetextorientation="radial",
            hovertemplate="<b>%{label}</b><br>%{value} employees<extra></extra>",
            maxdepth=3,
        )
    )
    fig.update_layout(height=420, margin=dict(l=6, r=6, t=6, b=6))
    return fig


def dept_role_risk_bars(df: pd.DataFrame) -> go.Figure:
    """Horizontal stacked headcount bars by Dept · Role, ordered by High burnout count."""
    if df.empty:
        return _empty()
    dept_short = {
        "Research & Development": "R&D",
        "Human Resources": "HR",
        "Sales": "Sales",
    }
    ct = (
        df.groupby(["Department", "JobRole", "BurnoutTier"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["High", "Medium", "Low"], fill_value=0)
        .reset_index()
    )
    ct["Total"] = ct[["High", "Medium", "Low"]].sum(axis=1)
    ct["Label"] = [
        f"{dept_short.get(d, d)} · {r}" for d, r in zip(ct["Department"], ct["JobRole"])
    ]
    ct = ct.sort_values(["High", "Total"], ascending=[True, True]).reset_index(drop=True)

    fig = go.Figure()
    for tier, min_txt in [("High", 12), ("Medium", 22), ("Low", 22)]:
        fig.add_trace(
            go.Bar(
                x=ct[tier],
                y=ct["Label"],
                orientation="h",
                name=f"{tier} risk",
                marker=dict(color=T.TIER_COLORS[tier], line=dict(color="#0b1220", width=1)),
                text=[str(int(v)) if v >= min_txt else "" for v in ct[tier]],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#0b1220", size=10),
                customdata=ct["Total"],
                hovertemplate=(
                    "<b>%{y}</b><br>" + tier + " risk: %{x} of %{customdata} employees<extra></extra>"
                ),
            )
        )

    max_tot = int(ct["Total"].max()) if len(ct) else 10
    fig.add_trace(
        go.Scatter(
            x=ct["Total"],
            y=ct["Label"],
            mode="text",
            text=[
                f"  {int(h)} high · {int(t)} total" if h > 0 else f"  0 high · {int(t)} total"
                for h, t in zip(ct["High"], ct["Total"])
            ],
            textposition="middle right",
            textfont=dict(color="#cbd5e1", size=10),
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.update_layout(
        barmode="stack",
        height=max(320, 34 * len(ct) + 80),
        xaxis=dict(title="Employees (headcount)", range=[0, max(20, max_tot * 1.32)]),
        yaxis=dict(title=""),
        legend=dict(orientation="h", y=1.08),
        margin=dict(l=10, r=16, t=34, b=10),
    )
    return fig


def dept_role_risk_matrix(df: pd.DataFrame) -> go.Figure:
    """Bubble matrix: Dept · Role rows x Burnout tier columns, sized by headcount."""
    if df.empty:
        return _empty()
    dept_short = {
        "Research & Development": "R&D",
        "Human Resources": "HR",
        "Sales": "Sales",
    }
    ct = (
        df.groupby(["Department", "JobRole", "BurnoutTier"], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["High", "Medium", "Low"], fill_value=0)
        .reset_index()
    )
    ct["Total"] = ct[["High", "Medium", "Low"]].sum(axis=1)
    ct["Label"] = [
        f"{dept_short.get(d, d)} · {r}  (n={int(t)})"
        for d, r, t in zip(ct["Department"], ct["JobRole"], ct["Total"])
    ]
    ct = ct.sort_values(["High", "Total"], ascending=[True, True]).reset_index(drop=True)

    max_cell = max(1, int(ct[["High", "Medium", "Low"]].to_numpy().max()))
    fig = go.Figure()
    tiers = [("High", 0, T.ROSE), ("Medium", 1, T.AMBER), ("Low", 2, T.GREEN)]

    for tier, col_x, color in tiers:
        vals = ct[tier].to_numpy(dtype=float)
        pcts = (vals / ct["Total"].to_numpy(dtype=float) * 100.0)
        sizes = np.where(vals > 0, np.clip(np.sqrt(vals / max_cell) * 28.0, 8.0, 28.0), 5.0)
        opacities = np.where(vals > 0, 0.88, 0.18)

        fig.add_trace(
            go.Scatter(
                x=[col_x - 0.18] * len(ct),
                y=ct["Label"],
                mode="markers",
                name=f"{tier} risk",
                marker=dict(
                    size=sizes,
                    color=color,
                    opacity=opacities.tolist(),
                    line=dict(color="#0b1220", width=1.4),
                ),
                customdata=np.stack([vals, pcts, ct["Total"]], axis=1),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    + tier
                    + " risk: %{customdata[0]:.0f} employees (%{customdata[1]:.1f}% of %{customdata[2]:.0f})<extra></extra>"
                ),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[col_x - 0.02] * len(ct),
                y=ct["Label"],
                mode="text",
                text=[
                    f"{int(v)} ({p:.0f}%)" if v > 0 else "0"
                    for v, p in zip(vals, pcts)
                ],
                textposition="middle right",
                textfont=dict(
                    color=[T.TEXT if v > 0 else T.MUTED for v in vals],
                    size=10,
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    fig.update_layout(
        height=max(340, 34 * len(ct) + 84),
        xaxis=dict(
            range=[-0.45, 2.65],
            tickvals=[0, 1, 2],
            ticktext=["High risk", "Medium risk", "Low risk"],
            side="top",
            showgrid=False,
            zeroline=False,
            tickfont=dict(color="#e2e8f0", size=11),
        ),
        yaxis=dict(
            title="",
            showgrid=True,
            gridcolor="rgba(148,163,184,0.10)",
        ),
        showlegend=False,
        margin=dict(l=10, r=16, t=44, b=12),
    )
    return fig


# -------------------------------------------------------------- career
def career_lines(df: pd.DataFrame, column: str, x_order: list[str]) -> go.Figure:
    """Glowing dual line: engagement and burnout across a career band."""
    grp = (
        df.groupby(column, observed=True)
        .agg(engagement=("EngagementIndex", "mean"), burnout=("BurnoutScore", "mean"),
             n=("EngagementIndex", "size"))
        .reindex(x_order)
        .reset_index()
    )
    grp["label"] = grp[column].astype(str)
    fig = go.Figure()
    x = grp["label"].tolist()
    _glow(fig, x, grp["engagement"], T.CYAN, 3)
    _glow(fig, x, grp["burnout"], T.ROSE, 2.4)
    fig.add_trace(
        go.Scatter(
            x=x, y=grp["engagement"], mode="lines+markers+text", name="Engagement",
            line=dict(color=T.CYAN, width=3, shape="spline"),
            marker=dict(size=8, color=T.CYAN, line=dict(color="#0b1220", width=2)),
            text=[f"{v:.1f}" if pd.notna(v) else "" for v in grp["engagement"]],
            textposition="top center",
            textfont=dict(color="#a5f3fc", size=10),
            customdata=grp["n"],
            hovertemplate="%{x}<br>Engagement %{y:.1f} · n=%{customdata}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x, y=grp["burnout"], mode="lines+markers+text", name="Burnout risk",
            line=dict(color=T.ROSE, width=2.6, dash="dot", shape="spline"),
            marker=dict(size=7, color=T.ROSE, line=dict(color="#0b1220", width=2)),
            text=[f"{v:.1f}" if pd.notna(v) else "" for v in grp["burnout"]],
            textposition="bottom center",
            textfont=dict(color=T.ROSE, size=10),
            hovertemplate="%{x}<br>Burnout %{y:.1f}<extra></extra>",
        )
    )
    fig.update_layout(
        height=300,
        yaxis=dict(title="Score (0-100)", range=[25, 75]),
        xaxis=dict(title=""),
        margin=dict(l=10, r=10, t=40, b=10),
        hovermode="x unified",
    )
    return fig


def tenure_area_line(df: pd.DataFrame) -> alt.Chart:
    """Altair layered area + line chart for Engagement vs Burnout across TenureBand."""
    x_order = ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"]
    grp = (
        df.groupby("TenureBand", observed=True)
        .agg(
            engagement=("EngagementIndex", "mean"),
            burnout=("BurnoutScore", "mean"),
            n=("EngagementIndex", "size"),
        )
        .reindex(x_order)
        .reset_index()
    )
    grp["TenureBand"] = grp["TenureBand"].astype(str)
    grp = grp.dropna(subset=["engagement", "burnout"]).copy()
    if grp.empty:
        return (
            alt.Chart(pd.DataFrame({"msg": ["No records match the current filters"]}))
            .mark_text(color=T.MUTED, fontSize=13)
            .encode(text="msg:N")
            .properties(height=300)
            .configure(background="transparent")
            .configure_view(strokeWidth=0)
        )

    y_lo = float(max(0, int((min(25.0, grp[["engagement", "burnout"]].min().min()) - 6.0) // 5 * 5)))
    y_hi = float(min(100.0, max(72.0, grp[["engagement", "burnout"]].max().max() + 8.0)))
    grp["base"] = y_lo
    grp["eng_lbl"] = grp["engagement"].map(lambda v: f"{v:.1f}")
    grp["burn_lbl"] = grp["burnout"].map(lambda v: f"{v:.1f}")

    long = grp.melt(
        id_vars=["TenureBand", "n", "engagement", "burnout"],
        value_vars=["engagement", "burnout"],
        var_name="raw_metric",
        value_name="score",
    )
    long["Metric"] = long["raw_metric"].map(
        {"engagement": "Engagement", "burnout": "Burnout risk"}
    )

    x_enc = alt.X(
        "TenureBand:O",
        sort=x_order,
        scale=alt.Scale(domain=x_order, paddingInner=0.15, paddingOuter=0.25),
        axis=alt.Axis(
            title=None,
            labelAngle=0,
            labelColor=T.MUTED,
            labelFontSize=11,
            domainColor="rgba(148,163,184,0.22)",
            tickColor="rgba(148,163,184,0.22)",
            grid=True,
            gridColor="rgba(148,163,184,0.10)",
        ),
    )
    y_scale = alt.Scale(domain=[y_lo, y_hi], nice=False)
    y_axis = alt.Axis(
        title="Score (0-100)",
        titleColor=T.MUTED,
        titleFontSize=11,
        labelColor=T.MUTED,
        labelFontSize=11,
        domainColor="rgba(148,163,184,0.22)",
        tickColor="rgba(148,163,184,0.22)",
        gridColor="rgba(148,163,184,0.10)",
    )
    tooltips = [
        alt.Tooltip("TenureBand:O", title="Tenure"),
        alt.Tooltip("engagement:Q", title="Engagement", format=".1f"),
        alt.Tooltip("burnout:Q", title="Burnout risk", format=".1f"),
        alt.Tooltip("n:Q", title="Employees", format=","),
    ]

    area_grad = alt.Gradient(
        gradient="linear",
        stops=[
            alt.GradientStop(color="rgba(34, 211, 238, 0.03)", offset=0),
            alt.GradientStop(color="rgba(34, 211, 238, 0.26)", offset=1),
        ],
        x1=1, x2=1, y1=1, y2=0,
    )

    area = (
        alt.Chart(grp)
        .mark_area(color=area_grad, interpolate="monotone")
        .encode(
            x=x_enc,
            y=alt.Y("engagement:Q", scale=y_scale, axis=y_axis),
            y2="base:Q",
            tooltip=tooltips,
        )
    )

    lines = (
        alt.Chart(long)
        .mark_line(strokeWidth=2.8, interpolate="monotone")
        .encode(
            x=x_enc,
            y=alt.Y("score:Q", scale=y_scale, axis=y_axis),
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(domain=["Engagement", "Burnout risk"], range=[T.CYAN, T.ROSE]),
                legend=alt.Legend(
                    title=None,
                    orient="top",
                    direction="horizontal",
                    labelColor=T.TEXT,
                    labelFontSize=11,
                    symbolStrokeWidth=3,
                ),
            ),
            strokeDash=alt.StrokeDash(
                "Metric:N",
                scale=alt.Scale(domain=["Engagement", "Burnout risk"], range=[[1, 0], [6, 4]]),
                legend=None,
            ),
            tooltip=tooltips,
        )
    )

    points = (
        alt.Chart(long)
        .mark_point(filled=True, size=85, stroke="#0b1220", strokeWidth=1.8, opacity=1.0)
        .encode(
            x=x_enc,
            y=alt.Y("score:Q", scale=y_scale, axis=y_axis),
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(domain=["Engagement", "Burnout risk"], range=[T.CYAN, T.ROSE]),
                legend=None,
            ),
            tooltip=tooltips,
        )
    )

    eng_labels = (
        alt.Chart(grp)
        .mark_text(dy=-13, color="#a5f3fc", fontSize=11, fontWeight="bold")
        .encode(x=x_enc, y=alt.Y("engagement:Q", scale=y_scale), text="eng_lbl:N")
    )
    burn_labels = (
        alt.Chart(grp)
        .mark_text(dy=16, color=T.ROSE, fontSize=11, fontWeight="bold")
        .encode(x=x_enc, y=alt.Y("burnout:Q", scale=y_scale), text="burn_lbl:N")
    )

    return (
        alt.layer(area, lines, points, eng_labels, burn_labels)
        .properties(height=300)
        .configure(background="transparent", font=T.FONT)
        .configure_view(strokeWidth=0)
    )


def animated_level_bars(df: pd.DataFrame) -> go.Figure:
    """Animated bars: engagement by department, stepping through job levels."""
    metric = "EngagementIndex"
    levels = sorted(df["JobLevel"].unique())
    depts = [d for d in ["Human Resources", "Research & Development", "Sales"]
             if d in df["Department"].unique()]
    if not levels:
        return _empty()
    base = (
        df.groupby(["JobLevel", "Department"], observed=True)[metric].mean().reset_index()
    )
    counts = df.groupby(["JobLevel", "Department"], observed=True).size().reset_index(name="n")
    merged = base.merge(counts, on=["JobLevel", "Department"], how="left")

    def frame(level: int) -> list[go.Bar]:
        sub = merged[merged["JobLevel"] == level].set_index("Department").reindex(depts)
        sub["n"] = sub["n"].fillna(0).astype(int)
        return [
            go.Bar(
                x=sub.index.tolist(),
                y=sub[metric].fillna(0).round(1).tolist(),
                marker=dict(
                    color=sub[metric].fillna(0).tolist(),
                    colorscale=[[0, "#0e7490"], [0.5, T.CYAN], [1, "#a5f3fc"]],
                    showscale=False,
                    line=dict(color="rgba(165,243,252,0.35)", width=0.8),
                ),
                text=[f"{v:.1f}" if pd.notna(v) else "" for v in sub[metric]],
                textposition="outside",
                textfont=dict(color="#e2e8f0", size=12),
                customdata=sub["n"].tolist(),
                hovertemplate="<b>%{x}</b><br>Engagement %{y:.1f}<br>n=%{customdata}<extra></extra>",
            )
        ]

    first = merged[merged["JobLevel"] == levels[0]].set_index("Department").reindex(depts)
    fig = go.Figure(
        data=[
            go.Bar(
                x=depts,
                y=first[metric].fillna(0).tolist(),
                marker=dict(
                    color=first[metric].fillna(0).tolist(),
                    colorscale=[[0, "#0e7490"], [0.5, T.CYAN], [1, "#a5f3fc"]],
                    showscale=False,
                ),
                text=[f"{v:.1f}" if pd.notna(v) else "" for v in first[metric]],
                textposition="outside",
                textfont=dict(color="#e2e8f0", size=12),
                hovertemplate="<b>%{x}</b><br>%{y:.1f}<extra></extra>",
            )
        ],
        frames=[go.Frame(data=frame(lv), name=str(lv)) for lv in levels],
    )
    fig.update_layout(
        height=395,
        yaxis=dict(title="Mean engagement", range=[0, 75], automargin=True),
        xaxis=dict(title=""),
        margin=dict(l=48, r=12, t=52, b=110),
        updatemenus=[
            dict(
                type="buttons",
                direction="right",
                x=0.0, y=1.15, xanchor="left",
                showactive=False,
                bgcolor="rgba(15,23,42,0.9)",
                bordercolor="rgba(34,211,238,0.35)",
                font=dict(color=T.CYAN),
                buttons=[
                    dict(
                        label="▶  Play levels",
                        method="animate",
                        args=[
                            None,
                            dict(
                                frame=dict(duration=850, redraw=True),
                                transition=dict(duration=450, easing="cubic-in-out"),
                                fromcurrent=True,
                            ),
                        ],
                    ),
                    dict(
                        label="❚❚  Pause",
                        method="animate",
                        args=[[None], dict(frame=dict(duration=0, redraw=False),
                                           mode="immediate")],
                    ),
                ],
            ),
            dict(
                type="buttons",
                direction="right",
                x=0.0, y=-0.16, xanchor="left",
                showactive=True,
                bgcolor="rgba(15,23,42,0.92)",
                bordercolor="rgba(34,211,238,0.30)",
                font=dict(color="#f1f5f9", size=10),
                buttons=[
                    dict(
                        label=f"Level {lv}",
                        method="animate",
                        args=[[str(lv)], dict(frame=dict(duration=520, redraw=True),
                                              transition=dict(duration=330),
                                              mode="immediate")],
                    )
                    for lv in levels
                ],
            ),
        ],
    )
    fig.add_annotation(
        text="Job level 1 → 5 · press play or pick a level",
        x=0.0, y=-0.42, xref="paper", yref="paper", showarrow=False,
        font=dict(color=T.MUTED, size=9),
    )
    return fig


def promotion_gap(df: pd.DataFrame) -> go.Figure:
    """Engagement line over burnout bars by years since last promotion.

    Both scores live on the same 0-100 scale, so they share one axis -
    no twin axis, no misleading crossing.
    """
    grp = (
        df.groupby("PromotionBand", observed=True)
        .agg(engagement=("EngagementIndex", "mean"), burnout=("BurnoutScore", "mean"),
             n=("EngagementIndex", "size"))
        .reset_index()
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=grp["PromotionBand"].astype(str),
            y=grp["burnout"],
            name="Burnout risk",
            marker=dict(
                color="rgba(251,113,133,0.45)",
                line=dict(color=T.ROSE, width=1),
            ),
            text=[f"{v:.0f}" for v in grp["burnout"]],
            textposition="outside",
            textfont=dict(color=T.ROSE, size=10),
            customdata=grp["n"],
            hovertemplate="%{x}<br>Burnout %{y:.1f} · n=%{customdata}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=grp["PromotionBand"].astype(str),
            y=grp["engagement"],
            mode="lines+markers+text",
            name="Engagement",
            line=dict(color=T.CYAN, width=3),
            marker=dict(size=9, color=T.CYAN, line=dict(color="#0b1220", width=2)),
            text=[f"{v:.0f}" for v in grp["engagement"]],
            textposition="top center",
            textfont=dict(color="#a5f3fc", size=10),
            hovertemplate="%{x}<br>Engagement %{y:.1f}<extra></extra>",
        )
    )
    fig.update_layout(
        height=300,
        yaxis=dict(title="Score (0-100)", range=[0, 100]),
        xaxis=dict(title="Years since last promotion"),
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=1.14),
        bargap=0.5,
    )
    return fig


def stress_defs(df: pd.DataFrame) -> go.Figure:
    """Bubble: workload stress vs engagement, sized by headcount per role."""
    grp = (
        df.groupby("JobRole", observed=True)
        .agg(stress=("WorkloadStress", "mean"), engagement=("EngagementIndex", "mean"),
             n=("EngagementIndex", "size"), burnout=("BurnoutScore", "mean"))
        .reset_index()
    )
    fig = go.Figure(
        go.Scatter(
            x=grp["stress"],
            y=grp["engagement"],
            mode="markers+text",
            text=grp["JobRole"],
            textposition="top center",
            textfont=dict(size=9, color=T.MUTED),
            marker=dict(
                size=grp["n"] / 4,
                color=grp["burnout"],
                colorscale=[[0, T.GREEN], [0.5, T.AMBER], [1, T.ROSE]],
                line=dict(color="rgba(11,18,32,0.9)", width=1),
                showscale=True,
                colorbar=dict(title=dict(text="Burnout", font=dict(color=T.MUTED, size=10)),
                              tickfont=dict(color=T.MUTED, size=9), thickness=10,
                              outlinewidth=0),
            ),
            customdata=np.stack([grp["n"], grp["burnout"]], axis=1),
            hovertemplate="<b>%{text}</b><br>Stress %{x:.1f} · Engagement %{y:.1f}"
                          "<br>Burnout %{customdata[1]:.1f} · n=%{customdata[0]}<extra></extra>",
        )
    )
    fig.add_hline(y=df["EngagementIndex"].mean(),
                  line=dict(color="rgba(148,163,184,0.4)", width=1, dash="dot"))
    fig.add_vline(x=df["WorkloadStress"].mean(),
                  line=dict(color="rgba(148,163,184,0.4)", width=1, dash="dot"))
    fig.update_layout(
        height=380,
        xaxis=dict(title="Workload stress indicator (0-100)"),
        yaxis=dict(title="Engagement Index"),
        margin=dict(l=10, r=10, t=34, b=10),
    )
    return fig


def tier_donut(df: pd.DataFrame) -> go.Figure:
    """Burnout tier split as a donut."""
    counts = df["BurnoutTier"].value_counts().reindex(["Low", "Medium", "High"]).fillna(0)
    fig = go.Figure(
        go.Pie(
            labels=counts.index,
            values=counts.values,
            hole=0.60,
            marker=dict(colors=[T.TIER_COLORS[t] for t in counts.index],
                        line=dict(color="#0b1220", width=2)),
            texttemplate="<b>%{label}</b><br>%{value:,} (%{percent})",
            insidetextorientation="horizontal",
            insidetextfont=dict(color="#0b1220", size=10),
            outsidetextfont=dict(color=T.TEXT, size=10),
            hovertemplate="%{label}: %{value:,} employees (%{percent})<extra></extra>",
            sort=False,
        )
    )
    high = counts.get("High", 0)
    high_pct = (high / len(df) * 100) if len(df) else 0.0
    fig.add_annotation(
        text=(
            f"<b>{high:,.0f}</b><br>"
            f"<span style='font-size:10px;color:#8fa3bf'>high risk ({high_pct:.1f}%)</span>"
        ),
        x=0.5, y=0.5, showarrow=False, font=dict(color="#f8fafc", size=20),
    )
    fig.update_layout(
        height=295,
        margin=dict(l=12, r=12, t=42, b=36),
        legend=dict(orientation="h", y=1.14, x=0.5, xanchor="center"),
    )
    return fig
