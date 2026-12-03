"""Unit and Streamlit AppTest suite for the Palo Alto Networks diagnostic."""
from __future__ import annotations

import sys
import unittest
import warnings
from pathlib import Path

import altair as alt
import numpy as np
import plotly.graph_objects as go
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import charts as C
from src import data_prep as D
from src import metrics as M
from src import theme as T


class DataAndMetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = D.load_raw()
        cls.df = D.add_features(cls.raw)

    def test_validation_all_pass(self) -> None:
        checks = D.validate(self.raw)
        self.assertEqual(len(checks), 6)
        self.assertTrue((checks["status"] == "pass").all(), checks.to_dict("records"))

    def test_aligned_band_labels(self) -> None:
        self.assertEqual(list(self.df["TenureBand"].cat.categories), D.TENURE_LABELS)
        self.assertEqual(list(self.df["RoleTenureBand"].cat.categories), D.ROLE_TENURE_LABELS)
        self.assertEqual(list(self.df["PromotionBand"].cat.categories), D.PROMOTION_LABELS)
        self.assertEqual(list(self.df["CommuteBand"].cat.categories), D.COMMUTE_LABELS)

    def test_missing_satisfaction_and_wlb_imputation(self) -> None:
        corrupt = self.raw.head(20).copy()
        corrupt.loc[0, "JobSatisfaction"] = np.nan
        corrupt.loc[1, "WorkLifeBalance"] = np.nan
        out = D.add_features(corrupt)
        self.assertFalse(out["EngagementIndex"].isna().any())
        self.assertFalse(out["BurnoutScore"].isna().any())
        self.assertFalse(out["WorkLifeBalanceIndex"].isna().any())

    def test_kpis_and_attrition_context(self) -> None:
        k = M.kpis(self.df)
        self.assertEqual(k["headcount"], 1470.0)
        self.assertAlmostEqual(k["engagement"], 57.44, places=2)
        self.assertAlmostEqual(k["burnout"], 34.80, places=2)

        # Single outcome group must not emit RuntimeWarning from np.corrcoef
        stayed_only = self.df[self.df["Attrition"] == 0]
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", RuntimeWarning)
            ctx = M.attrition_context(stayed_only)
        self.assertEqual(len(caught), 0)
        self.assertTrue(np.isnan(ctx["corr_engagement"]))
        self.assertTrue(np.isnan(ctx["corr_burnout"]))

    def test_kpi_tile_pill_semantics(self) -> None:
        eng_high = T.kpi_tile("Engagement", "80.0", tier="High", good_high=True)
        eng_low = T.kpi_tile("Engagement", "40.0", tier="Low", good_high=True)
        burn_high = T.kpi_tile("Burnout", "80.0", tier="High", good_high=False)
        burn_low = T.kpi_tile("Burnout", "20.0", tier="Low", good_high=False)
        self.assertIn('pill good', eng_high)
        self.assertIn('pill bad', eng_low)
        self.assertIn('pill high', burn_high)
        self.assertIn('pill low', burn_low)


class ChartsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df = D.add_features(D.load_raw())
        cls.subset = D.apply_filters(
            cls.df,
            departments=["Sales"],
            roles=[],
            overtime="Overtime only",
            min_engagement=0.0,
            tenure=(0, 40),
        )
        cls.empty = cls.df.iloc[0:0]

    def test_all_charts_build_on_full_and_filtered(self) -> None:
        for frame in (self.df, self.subset):
            sat_sub = M.satisfaction_summary(frame)
            sat_org = M.satisfaction_summary(self.df)
            att = M.attrition_context(frame)
            figs = [
                C.engagement_gauge(float(frame["EngagementIndex"].mean()), "Medium"),
                C.satisfaction_radar(sat_sub, sat_org),
                C.engagement_histogram(frame),
                C.burnout_histogram(frame),
                C.attrition_donut(frame),
                C.department_bars(frame, 57.44),
                C.role_engagement_bars(frame, 57.44),
                C.tier_share_bars(frame, "JobRole"),
                C.commute_bars(frame),
                C.overtime_wlb_heatmap(M.overtime_wlb_matrix(frame), M.overtime_wlb_counts(frame)),
                C.stayed_vs_left_bars(att["by_status"]),
                C.travel_overtime_bars(frame),
                C.dept_role_risk_matrix(frame),
                C.career_lines(frame, "RoleTenureBand", D.ROLE_TENURE_LABELS),
                C.animated_level_bars(frame),
                C.promotion_gap(frame),
                C.tier_donut(frame),
            ]
            for fig in figs:
                self.assertIsInstance(fig, go.Figure)
            self.assertIsInstance(C.tenure_area_line(frame), (alt.LayerChart, alt.Chart))

    def test_empty_frame_guards(self) -> None:
        self.assertIsInstance(C.stayed_vs_left_bars(M.attrition_context(self.empty)["by_status"]), go.Figure)
        self.assertIsInstance(C.travel_overtime_bars(self.empty), go.Figure)
        self.assertIsInstance(C.dept_role_risk_matrix(self.empty), go.Figure)
        self.assertIsInstance(C.tenure_area_line(self.empty), (alt.LayerChart, alt.Chart))


class StreamlitAppTests(unittest.TestCase):
    def test_app_boot_filter_and_reset(self) -> None:
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=25)
        at.run()
        self.assertEqual(len(at.exception), 0, at.exception)

        # Toggle Overtime radio filter
        ot_radio = next(r for r in at.sidebar.radio if r.label == "Overtime")
        ot_radio.set_value("Overtime only")
        at.run()
        self.assertEqual(len(at.exception), 0, at.exception)

        # Repeated Reset filters clicks must reset cleanly without errors
        for _ in range(2):
            reset_btn = next(b for b in at.sidebar.button if b.label == "Reset filters")
            reset_btn.click()
            at.run()
            self.assertEqual(len(at.exception), 0, at.exception)

        ot_radio = next(r for r in at.sidebar.radio if r.label == "Overtime")
        self.assertEqual(ot_radio.value, "All")

    def test_empty_filter_warning(self) -> None:
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=25)
        at.run()
        dept_select = next(m for m in at.sidebar.multiselect if m.label == "Department")
        dept_select.set_value(["Human Resources"])
        min_slider = next(s for s in at.sidebar.slider if s.label == "Minimum engagement score")
        min_slider.set_value(100)
        tenure_slider = next(s for s in at.sidebar.slider if s.label == "Years at company")
        tenure_slider.set_value((39, 40))
        at.run()
        self.assertEqual(len(at.exception), 0, at.exception)
        self.assertTrue(len(at.warning) >= 1)


if __name__ == "__main__":
    unittest.main()
