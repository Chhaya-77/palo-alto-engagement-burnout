"""Recompute, record and assert the canonical numbers for this project.

Run:  python scripts/verify_numbers.py

Writes reports/canonical_numbers.json (the single source of truth every
document is checked against) and fails with a non-zero exit code if any
headline figure drifts from the expected value.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import metrics as M  # noqa: E402
from src.data_prep import (  # noqa: E402
    BURNOUT_BANDS,
    ENGAGEMENT_BANDS,
    SATISFACTION_COLS,
    add_features,
    load_raw,
    validate,
)

# Every value a document is allowed to quote. Recomputed below; a mismatch
# means the data or a rule changed and the written deliverables are stale.
EXPECTED = {
    "dataset.rows": 1470,
    "dataset.source_fields": 31,
    "dataset.missing_cells": 0,
    "dataset.duplicate_rows": 0,
    "dataset.attrition_count": 237,
    "dataset.attrition_rate_pct": 16.12,
    "kpis.engagement": 57.44,
    "kpis.burnout": 42.2,
    "kpis.high_burnout_share_pct": 8.91,
    "kpis.high_burnout_n": 131,
    "kpis.wlb_index": 58.71,
    "kpis.stability": 45.25,
    "kpis.workload_stress": 40.7,
    "kpis.low_engagement_share_pct": 11.97,
    "kpis.overtime_share_pct": 28.3,
    "engagement_bands.Low": 176,
    "engagement_bands.Medium": 972,
    "engagement_bands.High": 322,
    "burnout_tiers.Low": 736,
    "burnout_tiers.Medium": 603,
    "burnout_tiers.High": 131,
    "burnout_high_mean": 76.7,
    "overtime.count": 416,
    "overtime.burnout_yes": 64.0,
    "overtime.burnout_no": 33.6,
    "overtime.engagement_yes": 59.5,
    "overtime.engagement_no": 56.6,
    "overtime.balance_index_yes": 57.7,
    "overtime.balance_index_no": 59.1,
    "overtime_and_low_wlb.count": 126,
    "overtime_and_low_wlb.burnout": 76.9,
    "overtime_and_low_wlb.attrition_pct": 33.3,
    "engaged_and_high_burnout": 36,
    "low_engagement_high_burnout": 16,
    "attrition.by_engagement.Low": 34.1,
    "attrition.by_engagement.Medium": 14.8,
    "attrition.by_engagement.High": 10.2,
    "attrition.by_burnout.Low": 8.8,
    "attrition.by_burnout.Medium": 21.2,
    "attrition.by_burnout.High": 33.6,
    "corr.engagement_attrition": -0.183,
    "corr.burnout_attrition": 0.256,
    "corr.engagement_burnout": -0.058,
    "items.alpha": -0.005,
    "stability.below_40_pct": 35.6,
    "department.Human Resources": 57.67,
    "department.Research & Development": 57.67,
    "department.Sales": 56.89,
    "attrition.by_role.Sales Representative": 39.8,
    "attrition.by_role.Laboratory Technician": 23.9,
    "attrition.by_role.Research Director": 2.5,
    "attrition.by_years_in_role.0-1 yrs": 27.9,
    "attrition.by_years_in_role.6+ yrs": 10.2,
    "stagnation.burnout_4plus": 45.3,
    "stagnation.burnout_under_1": 41.5,
}


def cronbach_alpha(frame: pd.DataFrame) -> float:
    """Standardised Cronbach's alpha across the four items."""
    k = len(SATISFACTION_COLS)
    corr = frame[SATISFACTION_COLS].corr().values
    rbar = (corr.sum() - k) / (k * (k - 1))
    return float(k * rbar / (1 + (k - 1) * rbar))


def build_numbers(df: pd.DataFrame, raw: pd.DataFrame) -> dict:
    k = M.kpis(df)

    def pct(series) -> float:
        return round(float(series.mean() * 100), 1)

    bands = df["EngagementBand"].value_counts().reindex(["Low", "Medium", "High"])
    tiers = df["BurnoutTier"].value_counts().reindex(["Low", "Medium", "High"])
    ot = df.groupby("OverTime")["BurnoutScore"].mean()
    ot_eng = df.groupby("OverTime")["EngagementIndex"].mean()
    ot_wlb = df.groupby("OverTime")["WorkLifeBalanceIndex"].mean()
    both = df[(df["OverTime"] == "Yes") & (df["WorkLifeBalance"] <= 2)]
    attr_band = df.groupby("EngagementBand", observed=True)["Attrition"].mean() * 100
    attr_tier = df.groupby("BurnoutTier", observed=True)["Attrition"].mean() * 100
    promo = df.groupby("PromotionBand", observed=True)["BurnoutScore"].mean()
    role_tenure = df.groupby("RoleTenureBand", observed=True)["Attrition"].mean() * 100
    role_attr = df.groupby("JobRole")["Attrition"].mean() * 100
    dept_eng = df.groupby("Department")["EngagementIndex"].mean()

    return {
        "dataset": {
            "rows": int(len(df)),
            "source_fields": int(raw.shape[1]),
            "derived_fields": int(df.shape[1] - raw.shape[1]),
            "missing_cells": int(raw.isna().sum().sum()),
            "duplicate_rows": int(raw.duplicated().sum()),
            "attrition_count": int(df["Attrition"].sum()),
            "attrition_rate_pct": round(float(df["Attrition"].mean() * 100), 2),
            "mean_age": round(float(df["Age"].mean()), 1),
            "median_tenure": float(df["YearsAtCompany"].median()),
            "median_income": float(df["MonthlyIncome"].median()),
        },
        "rules": {
            "engagement": "mean(JobInvolvement, JobSatisfaction, "
            "EnvironmentSatisfaction, RelationshipSatisfaction); rescaled (x-1)/3*100",
            "engagement_bands": ENGAGEMENT_BANDS,
            "burnout": {
                "overtime": {"Yes": 40, "No": 10},
                "work_life_balance": {"1": 40, "2": 30, "3": 15, "4": 0},
                "job_satisfaction": {"1": 5, "2": 3},
                "environment_satisfaction": {"1": 5, "2": 3},
                "commute_km_gte": 15,
                "commute_points": 5,
                "stagnation_years_gte": 4,
                "stagnation_points": 5,
                "cap": 100,
            },
            "burnout_bands": BURNOUT_BANDS,
            "stability": "100 * (1 - population SD across the 4 items / 1.5)",
            "workload_stress": "overtime 45/5 + travel 30/10/0 + WLB 25/18/8/0 + commute>=15km +5",
        },
        "kpis": {
            "engagement": round(k["engagement"], 2),
            "burnout": round(k["burnout"], 2),
            "high_burnout_share_pct": round(k["high_burnout_share"], 2),
            "high_burnout_n": int(k["high_burnout_n"]),
            "wlb_index": round(k["wlb"], 2),
            "stability": round(k["stability"], 2),
            "workload_stress": round(k["stress"], 2),
            "low_engagement_share_pct": round(k["low_engagement_share"], 2),
            "overtime_share_pct": round(k["overtime_share"], 2),
        },
        "engagement_bands": {b: int(bands[b]) for b in bands.index},
        "engagement_band_pct": {b: round(float(bands[b] / len(df) * 100), 2) for b in bands.index},
        "burnout_tiers": {t: int(tiers[t]) for t in tiers.index},
        "burnout_tier_pct": {t: round(float(tiers[t] / len(df) * 100), 2) for t in tiers.index},
        "burnout_high_mean": round(float(df.loc[df["BurnoutTier"] == "High", "BurnoutScore"].mean()), 1),
        "items": {
            **{c: round(float(df[c].mean()), 3) for c in SATISFACTION_COLS},
            "alpha": round(cronbach_alpha(df), 3),
            "max_pairwise_abs_r": round(
                float(df[SATISFACTION_COLS].corr().abs().values[~np.eye(4, dtype=bool)].max()), 3
            ),
        },
        "overtime": {
            "count": int((df["OverTime"] == "Yes").sum()),
            "burnout_yes": round(float(ot["Yes"]), 1),
            "burnout_no": round(float(ot["No"]), 1),
            "engagement_yes": round(float(ot_eng["Yes"]), 1),
            "engagement_no": round(float(ot_eng["No"]), 1),
            "balance_index_yes": round(float(ot_wlb["Yes"]), 1),
            "balance_index_no": round(float(ot_wlb["No"]), 1),
            "high_tier_share_yes_pct": round(
                float((df[df["OverTime"] == "Yes"]["BurnoutTier"] == "High").mean() * 100), 1
            ),
            "high_tier_share_no_pct": round(
                float((df[df["OverTime"] == "No"]["BurnoutTier"] == "High").mean() * 100), 1
            ),
        },
        "overtime_and_low_wlb": {
            "count": int(len(both)),
            "burnout": round(float(both["BurnoutScore"].mean()), 1),
            "attrition_pct": round(float(both["Attrition"].mean() * 100), 1),
        },
        "engaged_and_high_burnout": int(
            ((df["EngagementBand"] == "High") & (df["BurnoutTier"] == "High")).sum()
        ),
        "low_engagement_high_burnout": int(
            ((df["EngagementBand"] == "Low") & (df["BurnoutTier"] == "High")).sum()
        ),
        "attrition": {
            "overall_pct": round(float(df["Attrition"].mean() * 100), 2),
            "by_engagement": {b: round(float(attr_band[b]), 1) for b in attr_band.index},
            "by_burnout": {t: round(float(attr_tier[t]), 1) for t in attr_tier.index},
            "by_department": {
                d: round(float(v), 1) for d, v in (df.groupby("Department")["Attrition"].mean() * 100).items()
            },
            "by_role": {r: round(float(v), 1) for r, v in role_attr.sort_values().items()},
            "by_years_in_role": {b: round(float(v), 1) for b, v in role_tenure.items()},
        },
        "corr": {
            "engagement_attrition": round(float(np.corrcoef(df["EngagementIndex"], df["Attrition"])[0, 1]), 3),
            "burnout_attrition": round(float(np.corrcoef(df["BurnoutScore"], df["Attrition"])[0, 1]), 3),
            "engagement_burnout": round(float(np.corrcoef(df["EngagementIndex"], df["BurnoutScore"])[0, 1]), 3),
        },
        "stability": {
            "mean": round(float(df["StabilityScore"].mean()), 1),
            "below_40_pct": round(float((df["StabilityScore"] < 40).mean() * 100), 1),
        },
        "workload": {
            "travel_attrition_pct": {
                t: round(float(v), 1)
                for t, v in (df.groupby("BusinessTravel")["Attrition"].mean() * 100).items()
            },
            "stress_by_overtime": {
                o: round(float(v), 1)
                for o, v in df.groupby("OverTime")["WorkloadStress"].mean().items()
            },
            "commute_burnout": {
                str(b): round(float(v), 1)
                for b, v in df.groupby("CommuteBand", observed=True)["BurnoutScore"].mean().items()
            },
        },
        "stagnation": {
            "burnout_under_1": round(float(promo["<1 yr"]), 1),
            "burnout_4plus": round(float(promo["4+ yrs"]), 1),
            "engagement_under_1": round(
                float(df[df["PromotionBand"] == "<1 yr"]["EngagementIndex"].mean()), 1
            ),
            "engagement_4plus": round(
                float(df[df["PromotionBand"] == "4+ yrs"]["EngagementIndex"].mean()), 1
            ),
        },
        "department": {d: round(float(v), 2) for d, v in dept_eng.items()},
    }


def flatten(node: dict, prefix: str = "") -> dict[str, float]:
    out: dict[str, float] = {}
    for key, value in node.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and not all(isinstance(v, (int, float)) for v in value.values()):
            out.update(flatten(value, path))
        elif isinstance(value, dict):
            out.update(flatten(value, path))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[path] = float(value)
    return out


def main() -> int:
    raw = load_raw()
    df = add_features(raw)
    checks = validate(raw)
    numbers = build_numbers(df, raw)
    flat = flatten(numbers)

    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    payload = {
        "source": "data/Palo Alto Networks.csv",
        "validation": checks.to_dict(orient="records"),
        "numbers": numbers,
    }
    (reports / "canonical_numbers.json").write_text(json.dumps(payload, indent=2) + "\n")

    print("DATA VALIDATION")
    print(checks.to_string(index=False))
    print("\nCANONICAL NUMBERS")
    print(f"  engagement index       {numbers['kpis']['engagement']}")
    print(f"  burnout score          {numbers['kpis']['burnout']} (high {numbers['kpis']['high_burnout_share_pct']}%)")
    print(f"  work-life balance      {numbers['kpis']['wlb_index']}")
    print(f"  stability              {numbers['kpis']['stability']}")
    print(f"  workload stress        {numbers['kpis']['workload_stress']}")
    print(f"  engagement bands       {numbers['engagement_bands']}")
    print(f"  burnout tiers          {numbers['burnout_tiers']}")
    print(f"  overtime + WLB<=2      {numbers['overtime_and_low_wlb']}")
    print(f"  attrition by band      {numbers['attrition']['by_engagement']}")
    print(f"  attrition by tier      {numbers['attrition']['by_burnout']}")

    missing = [key for key in EXPECTED if key not in flat]
    mismatches = []
    for key, expected in EXPECTED.items():
        if key not in flat:
            continue
        if not math.isclose(flat[key], float(expected), abs_tol=0.011):
            mismatches.append((key, expected, flat[key]))

    print(f"\nchecked {len(EXPECTED) - len(missing)} expected figures")
    if missing:
        print("MISSING KEYS:", missing)
    for key, expected, got in mismatches:
        print(f"MISMATCH {key}: expected {expected}, got {got}")
    if mismatches or missing:
        print("\nCanonical numbers changed. Update the expected table and re-check the documents.")
        return 1

    print("All canonical figures match. reports/canonical_numbers.json written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
