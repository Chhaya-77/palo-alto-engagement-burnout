"""Data loading, validation and feature engineering.

Every derived score in this project is computed here, once, so the
dashboard, the research paper and the executive summary all quote the
same arithmetic.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

_REV = 2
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
# scale (the halves and three-quarter marks of the scale), not sample
# quantiles: the same cut points apply to any future extract. They are
# the bands documented in the research paper and executive summary.
ENGAGEMENT_BANDS = [(0.0, 50.0, "Low"), (50.0, 75.0, "Medium"), (75.0, 100.01, "High")]

TIER_ORDER = ["Low", "Medium", "High"]
DEPARTMENT_ORDER = ["Human Resources", "Research & Development", "Sales"]
TENURE_LABELS = ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "21+ yrs"]
ROLE_TENURE_LABELS = ["0-1 yrs", "2-4 yrs", "5-7 yrs", "8+ yrs"]
PROMOTION_LABELS = ["0 yrs", "1-2 yrs", "3-5 yrs", "6+ yrs"]
COMMUTE_LABELS = ["1-5 km", "6-10 km", "11-20 km", "21+ km"]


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


def band(value: float, bands=ENGAGEMENT_BANDS) -> str:
    """Return the band label for a score."""
    for lo, hi, label in bands:
        if lo <= value < hi:
            return label
    return bands[-1][2]


def burnout_score(row: pd.Series) -> float:
    """0-100 Burnout Risk Score: overtime exposure plus depleted recovery.

    Half the scale is overtime (Yes 50 / No 0); the other half is
    recovery deficit, (4 - WorkLifeBalance) / 3 * 50, so WLB 1 costs the
    full 50 points, 2 costs 33.3, 3 costs 16.7 and 4 costs none. An
    employee working overtime with WLB = 1 scores 100.
    """
    score = 50.0 if row["OverTime"] == "Yes" else 0.0
    score += (4.0 - float(row["WorkLifeBalance"])) / 3.0 * 50.0
    return float(min(max(score, 0.0), 100.0))


def burnout_tier(row: pd.Series) -> str:
    """Rule-based burnout tier, as documented in every deliverable.

    High   = OverTime Yes AND WorkLifeBalance <= 2 (both signals present)
    Medium = exactly one of the two signals
    Low    = OverTime No AND WorkLifeBalance >= 3

    The tier is a screening flag for group-level review, not a clinical
    assessment, and it is independent of the continuous risk score.
    """
    overtime = row["OverTime"] == "Yes"
    low_balance = float(row["WorkLifeBalance"]) <= 2
    if overtime and low_balance:
        return "High"
    if overtime or low_balance:
        return "Medium"
    return "Low"


def workload_stress(row: pd.Series) -> float:
    """0-100 Workload Stress Indicator (overtime + business travel).

    Overtime is half the scale (Yes 50 / No 0); travel contributes the
    other half (Frequently 50 / Rarely 25 / Non-Travel 0).
    """
    score = 50.0 if row["OverTime"] == "Yes" else 0.0
    score += {"Travel_Frequently": 50.0, "Travel_Rarely": 25.0, "Non-Travel": 0.0}[
        row["BusinessTravel"]
    ]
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

    # Guard: impute the item median if any ordinal rating is missing,
    # so engagement and burnout never silently drop a record.
    for col in SATISFACTION_COLS + ["WorkLifeBalance"]:
        if out[col].isna().any():
            out[col] = out[col].fillna(out[col].median())

    out["EngagementIndex"] = minmax(out[SATISFACTION_COLS].mean(axis=1), 1.0, 4.0).round(6)
    out["EngagementBand"] = pd.Categorical(
        [band(v, ENGAGEMENT_BANDS) for v in out["EngagementIndex"]],
        categories=TIER_ORDER,
        ordered=True,
    )
    out["BurnoutScore"] = out.apply(burnout_score, axis=1)
    out["BurnoutTier"] = pd.Categorical(
        [burnout_tier(r) for _, r in out.iterrows()],
        categories=TIER_ORDER,
        ordered=True,
    )
    out["WorkLifeBalanceIndex"] = minmax(out["WorkLifeBalance"], 1, 4)
    out["StabilityScore"] = out.apply(satisfaction_stability, axis=1)
    out["WorkloadStress"] = out.apply(workload_stress, axis=1)
    out["SatisfactionMean"] = out[SATISFACTION_COLS].mean(axis=1)
    out["AttritionLabel"] = out["Attrition"].map({1: "Left", 0: "Stayed"})
    out["RecordID"] = ["PA-" + str(i + 1).zfill(4) for i in range(len(out))]

    # Tenure / role-stage bands matching docs/research_paper.md.
    out["TenureBand"] = pd.cut(
        out["YearsAtCompany"],
        [-1, 2, 5, 10, 20, 100],
        labels=TENURE_LABELS,
    )
    out["RoleTenureBand"] = pd.cut(
        out["YearsInCurrentRole"],
        [-1, 1, 4, 7, 100],
        labels=ROLE_TENURE_LABELS,
    )
    out["PromotionBand"] = pd.cut(
        out["YearsSinceLastPromotion"],
        [-1, 0, 2, 5, 100],
        labels=PROMOTION_LABELS,
    )
    out["CommuteBand"] = pd.cut(
        out["DistanceFromHome"],
        [0, 5, 10, 20, 100],
        labels=COMMUTE_LABELS,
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
