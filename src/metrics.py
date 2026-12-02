"""Aggregations and KPI definitions used by the dashboard and the docs."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data_prep import DEPARTMENT_ORDER, SATISFACTION_COLS, TIER_ORDER


def kpis(df: pd.DataFrame) -> dict[str, float]:
    """Headline KPIs for the current filtered population."""
    n = len(df)
    if n == 0:
        return {}
    return {
        "headcount": float(n),
        "engagement": float(df["EngagementIndex"].mean()),
        "burnout": float(df["BurnoutScore"].mean()),
        "high_burnout_share": float((df["BurnoutTier"] == "High").mean() * 100),
        "high_burnout_n": float((df["BurnoutTier"] == "High").sum()),
        "wlb": float(df["WorkLifeBalanceIndex"].mean()),
        "stability": float(df["StabilityScore"].mean()),
        "stress": float(df["WorkloadStress"].mean()),
        "attrition": float(df["Attrition"].mean() * 100),
        "leavers": float(df["Attrition"].sum()),
        "low_engagement_share": float((df["EngagementBand"] == "Low").mean() * 100),
        "overtime_share": float((df["OverTime"] == "Yes").mean() * 100),
    }


def satisfaction_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Mean score (1-4) and % favourable (3-4) per engagement item."""
    rows = []
    for col in SATISFACTION_COLS:
        rows.append(
            {
                "item": col,
                "mean": df[col].mean(),
                "favourable_pct": (df[col] >= 3).mean() * 100,
                "unfavourable_pct": (df[col] <= 2).mean() * 100,
            }
        )
    return pd.DataFrame(rows)


def engagement_by(df: pd.DataFrame, column: str, min_n: int = 1) -> pd.DataFrame:
    """Mean engagement, burnout and headcount for each level of a column."""
    grp = (
        df.groupby(column, observed=True)
        .agg(
            engagement=("EngagementIndex", "mean"),
            burnout=("BurnoutScore", "mean"),
            headcount=("EngagementIndex", "size"),
            attrition=("Attrition", "mean"),
        )
        .reset_index()
    )
    grp = grp[grp["headcount"] >= min_n]
    if column == "Department":
        grp["_order"] = grp[column].map({d: i for i, d in enumerate(DEPARTMENT_ORDER)})
        grp = grp.sort_values("_order").drop(columns="_order")
    return grp


def overtime_wlb_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Mean engagement on an OverTime x WorkLifeBalance grid (rows: OT)."""
    pivot = df.pivot_table(
        index="OverTime",
        columns="WorkLifeBalance",
        values="EngagementIndex",
        aggfunc="mean",
    ).reindex(index=["No", "Yes"], columns=[1, 2, 3, 4])
    return pivot


def overtime_wlb_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Headcount on an OverTime x WorkLifeBalance grid."""
    return (
        df.pivot_table(
            index="OverTime",
            columns="WorkLifeBalance",
            values="EngagementIndex",
            aggfunc="size",
            fill_value=0,
        )
        .reindex(index=["No", "Yes"], columns=[1, 2, 3, 4])
        .fillna(0)
        .astype(int)
    )


def burnout_segments(df: pd.DataFrame) -> pd.DataFrame:
    """Share of each department/role in the High burnout tier."""
    out = (
        df.groupby(["Department", "JobRole"], observed=True)
        .agg(
            headcount=("BurnoutScore", "size"),
            high=("BurnoutTier", lambda s: (s == "High").mean() * 100),
            medium=("BurnoutTier", lambda s: (s == "Medium").mean() * 100),
            low=("BurnoutTier", lambda s: (s == "Low").mean() * 100),
            mean_burnout=("BurnoutScore", "mean"),
        )
        .reset_index()
        .sort_values("high", ascending=False)
    )
    return out


def tier_crosstab(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Share of each level of a column falling in each burnout tier."""
    ct = pd.crosstab(df[column], df["BurnoutTier"], normalize="index") * 100
    ct = ct.reindex(columns=TIER_ORDER, fill_value=0)
    return ct


def career_table(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Engagement + attrition by a career-stage band."""
    return (
        df.groupby(column, observed=True)
        .agg(
            engagement=("EngagementIndex", "mean"),
            burnout=("BurnoutScore", "mean"),
            attrition=("Attrition", "mean"),
            headcount=("EngagementIndex", "size"),
        )
        .reset_index()
    )


def attrition_context(df: pd.DataFrame) -> dict[str, pd.DataFrame | float]:
    """Descriptive engagement/attrition joins. Explicitly not causal."""
    by_band = (
        df.groupby("EngagementBand", observed=True)
        .agg(headcount=("Attrition", "size"), attrition=("Attrition", "mean"))
        .reindex(TIER_ORDER)
        .reset_index()
    )
    by_band["attrition"] *= 100

    by_tier = (
        df.groupby("BurnoutTier", observed=True)
        .agg(headcount=("Attrition", "size"), attrition=("Attrition", "mean"))
        .reindex(TIER_ORDER)
        .reset_index()
    )
    by_tier["attrition"] *= 100

    by_status = (
        df.groupby("AttritionLabel")
        .agg(
            headcount=("EngagementIndex", "size"),
            engagement=("EngagementIndex", "mean"),
            burnout=("BurnoutScore", "mean"),
            wlb=("WorkLifeBalanceIndex", "mean"),
        )
        .reindex(["Stayed", "Left"])
    )

    return {
        "by_band": by_band,
        "by_tier": by_tier,
        "by_status": by_status,
        "corr_engagement": float(np.corrcoef(df["EngagementIndex"], df["Attrition"])[0, 1]),
        "corr_burnout": float(np.corrcoef(df["BurnoutScore"], df["Attrition"])[0, 1]),
    }


def watchlist(df: pd.DataFrame) -> pd.DataFrame:
    """Employees needing a manager conversation, highest priority first.

    Priority blends low engagement and high burnout: an employee who is
    disengaged *and* exhausted outranks someone with only one signal.
    """
    out = df.copy()
    out["Priority"] = (
        0.45 * (100.0 - out["EngagementIndex"]) + 0.55 * out["BurnoutScore"]
    ).round(1)

    def reason(row: pd.Series) -> str:
        bits = []
        if row["OverTime"] == "Yes":
            bits.append("Overtime")
        if row["WorkLifeBalance"] <= 2:
            bits.append(f"WLB level {int(row['WorkLifeBalance'])}")
        if row["JobSatisfaction"] <= 2:
            bits.append("Low job satisfaction")
        if row["EnvironmentSatisfaction"] <= 2:
            bits.append("Low environment satisfaction")
        if row["YearsSinceLastPromotion"] >= 4:
            bits.append(f"{int(row['YearsSinceLastPromotion'])} yrs since promotion")
        if row["DistanceFromHome"] >= 15:
            bits.append(f"{int(row['DistanceFromHome'])} km commute")
        return "; ".join(bits) if bits else "Monitor"

    out["Driver"] = out.apply(reason, axis=1)
    cols = [
        "RecordID",
        "Department",
        "JobRole",
        "JobLevel",
        "YearsAtCompany",
        "EngagementIndex",
        "BurnoutScore",
        "BurnoutTier",
        "WorkLifeBalance",
        "OverTime",
        "Priority",
        "Driver",
    ]
    return out.sort_values("Priority", ascending=False)[cols].reset_index(drop=True)


def role_engagement_gap(df: pd.DataFrame) -> pd.DataFrame:
    """Role-level engagement vs the org mean, with headcount."""
    grp = engagement_by(df, "JobRole")
    grp["gap"] = grp["engagement"] - df["EngagementIndex"].mean()
    return grp.sort_values("engagement")
