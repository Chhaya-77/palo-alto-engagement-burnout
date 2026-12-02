"""Data loading, validation and feature engineering.

Every derived score in this project is computed here, once, so the
dashboard, the research paper and the executive summary all quote the
same arithmetic.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "Palo Alto Networks.csv"

# The four 1-4 ordinal items that make up the engagement construct.
SATISFACTION_COLS = [
    "JobInvolvement",
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "RelationshipSatisfaction",
]
SATISFACTION_LABELS = {
    "JobInvolvement": "Job involvement",
    "JobSatisfaction": "Job satisfaction",
    "EnvironmentSatisfaction": "Environment satisfaction",
    "RelationshipSatisfaction": "Relationship satisfaction",
}

# Engagement bands are fixed policy thresholds on the normalized 0-100
# scale (rounded thirds of the scale), not sample quantiles: the same
# cut points apply to any future extract.
ENGAGEMENT_BANDS = [(0.0, 40.0, "Low"), (40.0, 70.0, "Medium"), (70.0, 100.01, "High")]
BURNOUT_BANDS = [(0.0, 40.0, "Low"), (40.0, 70.0, "Medium"), (70.0, 100.01, "High")]

TIER_ORDER = ["Low", "Medium", "High"]
DEPARTMENT_ORDER = ["Human Resources", "Research & Development", "Sales"]


def load_raw(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Read the source CSV, normalizing column names."""
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    return df


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Run explicit data-quality checks and return one row per check.

    The checks cover the assumptions the scoring depends on: complete
    rows, ordinal items inside their documented 1-4 domain, no
    duplicated records, and a binary attrition target.
    """
    checks: list[dict[str, object]] = []

    checks.append(
        {
            "check": "Row count",
            "detail": f"{len(df):,} employee records",
            "status": "pass" if len(df) > 0 else "fail",
        }
    )
    missing = int(df.isna().sum().sum())
    checks.append(
        {
            "check": "Missing values",
            "detail": f"{missing} cells empty across {df.shape[1]} columns",
            "status": "pass" if missing == 0 else "warn",
        }
    )
    null_sat = int(df[SATISFACTION_COLS].isna().sum().sum())
    checks.append(
        {
            "check": "Satisfaction items present",
            "detail": f"{null_sat} missing across the 4 engagement items",
            "status": "pass" if null_sat == 0 else "warn",
        }
    )

    out_of_range = []
    for col in SATISFACTION_COLS + ["WorkLifeBalance"]:
        bad = df[~df[col].between(1, 4)]
        if len(bad):
            out_of_range.append(f"{col}: {len(bad)}")
    checks.append(
        {
            "check": "Ordinal items in 1-4 domain",
            "detail": "All 5 ordinal items valid (1-4)"
            if not out_of_range
            else "; ".join(out_of_range),
            "status": "pass" if not out_of_range else "fail",
        }
    )

    dupes = int(df.duplicated().sum())
    checks.append(
        {
            "check": "Duplicate records",
            "detail": f"{dupes} exact duplicate rows",
            "status": "pass" if dupes == 0 else "warn",
        }
    )

    binary_target = set(df["Attrition"].dropna().unique())
    checks.append(
        {
            "check": "Attrition encoding",
            "detail": f"values {sorted(binary_target)} (1 = left)",
            "status": "pass" if binary_target <= {0, 1} else "fail",
        }
    )

    return pd.DataFrame(checks)


def minmax(series: pd.Series, lo: float, hi: float) -> pd.Series:
    """Min-max scale a series from [lo, hi] onto [0, 100], clipped."""
    scaled = (series.astype(float) - lo) / (hi - lo) * 100.0
    return scaled.clip(0.0, 100.0)


def band(value: float, bands=BURNOUT_BANDS) -> str:
    """Return the band label for a score."""
    for lo, hi, label in bands:
        if lo <= value < hi:
            return label
    return bands[-1][2]


def burnout_score(row: pd.Series) -> float:
    """Transparent 0-100 additive burnout risk score.

    Points (max 100):
      * Overtime             Yes 40 / No 10
      * Work-life balance    1:40  2:30  3:15  4:0
      * Job satisfaction     1:5   2:3   else 0
      * Environment sat.     1:5   2:3   else 0
      * Commute >= 15 km     +5
      * >= 4 yrs since promo +5

    Overtime and work-life balance carry 70 of the 100 points, so every
    employee working overtime with WLB <= 2 lands in the High tier by
    construction. High tier = score >= 70.
    """
    score = 40.0 if row["OverTime"] == "Yes" else 10.0
    score += {1: 40.0, 2: 30.0, 3: 15.0, 4: 0.0}[int(row["WorkLifeBalance"])]
    score += {1: 5.0, 2: 3.0}.get(int(row["JobSatisfaction"]), 0.0)
    score += {1: 5.0, 2: 3.0}.get(int(row["EnvironmentSatisfaction"]), 0.0)
    if row["DistanceFromHome"] >= 15:
        score += 5.0
    if row["YearsSinceLastPromotion"] >= 4:
        score += 5.0
    return float(min(score, 100.0))


def workload_stress(row: pd.Series) -> float:
    """0-100 Workload Stress Indicator (overtime, travel, balance, commute).

    Overtime 45/5, travel 30/10/0 (frequent/rare/none), work-life balance
    25/18/8/0 for levels 1-4, and commute >= 15 km adds 5. Capped at 100.
    """
    score = 45.0 if row["OverTime"] == "Yes" else 5.0
    score += {"Travel_Frequently": 30.0, "Travel_Rarely": 10.0, "Non-Travel": 0.0}[
        row["BusinessTravel"]
    ]
    score += {1: 25.0, 2: 18.0, 3: 8.0, 4: 0.0}[int(row["WorkLifeBalance"])]
    if row["DistanceFromHome"] >= 15:
        score += 5.0
    return float(min(score, 100.0))


def satisfaction_stability(row: pd.Series) -> float:
    """0-100 consistency of the four satisfaction items.

    100 means all four items agree exactly; 0 means the maximum possible
    spread on a 1-4 scale (population SD 1.5). Low values flag uneven
    experience - e.g. high job involvement paired with poor environment.
    """
    sd = float(np.std(row[SATISFACTION_COLS].astype(float).values))
    return float(np.clip(100.0 * (1.0 - sd / 1.5), 0.0, 100.0))


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Attach every derived column used by the dashboard."""
    out = df.copy()

    # Guard: impute the item median only if a satisfaction value is
    # missing, so the index never silently drops a record.
    for col in SATISFACTION_COLS:
        if out[col].isna().any():
            out[col] = out[col].fillna(out[col].median())

    out["EngagementIndex"] = minmax(out[SATISFACTION_COLS].mean(axis=1), 1.0, 4.0)
    out["EngagementBand"] = pd.Categorical(
        [band(v, ENGAGEMENT_BANDS) for v in out["EngagementIndex"]],
        categories=TIER_ORDER,
        ordered=True,
    )
    out["BurnoutScore"] = out.apply(burnout_score, axis=1)
    out["BurnoutTier"] = pd.Categorical(
        [band(v) for v in out["BurnoutScore"]], categories=TIER_ORDER, ordered=True
    )
    out["WorkLifeBalanceIndex"] = minmax(out["WorkLifeBalance"], 1, 4)
    out["StabilityScore"] = out.apply(satisfaction_stability, axis=1)
    out["WorkloadStress"] = out.apply(workload_stress, axis=1)
    out["SatisfactionMean"] = out[SATISFACTION_COLS].mean(axis=1)
    out["AttritionLabel"] = out["Attrition"].map({1: "Left", 0: "Stayed"})
    out["RecordID"] = ["PA-" + str(i + 1).zfill(4) for i in range(len(out))]

    # Tenure / role-stage bands used by the career module.
    out["TenureBand"] = pd.cut(
        out["YearsAtCompany"],
        [-1, 2, 5, 10, 100],
        labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"],
    )
    out["RoleTenureBand"] = pd.cut(
        out["YearsInCurrentRole"],
        [-1, 1, 3, 5, 100],
        labels=["0-1 yrs", "2-3 yrs", "4-5 yrs", "6+ yrs"],
    )
    out["PromotionBand"] = pd.cut(
        out["YearsSinceLastPromotion"],
        [-1, 0, 1, 3, 100],
        labels=["<1 yr", "1 yr", "2-3 yrs", "4+ yrs"],
    )
    out["CommuteBand"] = pd.cut(
        out["DistanceFromHome"],
        [0, 5, 10, 20, 100],
        labels=["1-5 km", "6-10 km", "11-20 km", "21+ km"],
    )
    return out


def apply_filters(
    df: pd.DataFrame,
    departments: list[str] | None = None,
    roles: list[str] | None = None,
    overtime: str = "All",
    min_engagement: float = 0.0,
    tenure: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Filter the feature frame. Empty selections mean 'no restriction'."""
    out = df
    if departments:
        out = out[out["Department"].isin(departments)]
    if roles:
        out = out[out["JobRole"].isin(roles)]
    if overtime == "Overtime only":
        out = out[out["OverTime"] == "Yes"]
    elif overtime == "No overtime":
        out = out[out["OverTime"] == "No"]
    out = out[out["EngagementIndex"] >= min_engagement]
    if tenure is not None:
        out = out[out["YearsAtCompany"].between(tenure[0], tenure[1])]
    return out
