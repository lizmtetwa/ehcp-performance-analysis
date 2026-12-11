import unittest
from pathlib import Path

import pandas as pd

from ehcp_performance.analysis import (
    build_annual_comparison,
    build_request_trend,
    build_request_volume_chart,
    build_timing_bands,
    build_timeliness_gap,
    build_timeliness_trend,
    clean_requests,
    clean_timeliness,
    read_dataset,
    validation_summary,
)


ROOT = Path(__file__).resolve().parents[1]


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requests_raw = read_dataset(ROOT / "data" / "ehcp.csv")
        cls.timeliness_raw = read_dataset(ROOT / "data" / "timeliness_20_week.csv")
        cls.requests = clean_requests(cls.requests_raw)
        cls.timeliness = clean_timeliness(cls.timeliness_raw)
        cls.comparison = build_annual_comparison(cls.requests, cls.timeliness)

    def test_request_data_retains_2025_separately(self):
        hampshire = self.requests[
            (self.requests["year"] == 2025)
            & (self.requests["geography"] == "Hampshire")
        ]
        self.assertEqual(len(hampshire), 1)
        self.assertEqual(hampshire.iloc[0]["requests"], 4159)
        self.assertNotIn(2025, self.timeliness["year"].tolist())

    def test_join_contains_only_comparable_years_and_does_not_double_count(self):
        comparison = self.comparison
        self.assertEqual(len(comparison), 12)
        self.assertEqual(set(comparison["year"]), set(range(2019, 2025)))
        self.assertEqual(comparison.duplicated(["year", "geography"]).sum(), 0)
        hampshire_2024 = comparison[
            (comparison["year"] == 2024)
            & (comparison["geography"] == "Hampshire")
        ].iloc[0]
        self.assertEqual(hampshire_2024["requests"], 3932)
        self.assertEqual(hampshire_2024["plans_issued"], 2340)
        self.assertAlmostEqual(hampshire_2024["percent_within_20_weeks"], 41.0)

    def test_request_trend_visualisation_is_indexed_per_geography(self):
        trend = build_request_trend(self.requests)
        self.assertEqual(len(trend), 12)
        self.assertTrue(trend["year"].between(2019, 2024).all())
        baselines = trend[trend["year"] == 2019]
        self.assertTrue((baselines["Index (2019 = 100)"] == 100).all())
        hampshire_2024 = trend[
            (trend["year"] == 2024) & (trend["geography"] == "Hampshire")
        ].iloc[0]
        self.assertAlmostEqual(hampshire_2024["Index (2019 = 100)"], 192.9343, places=3)

    def test_absolute_request_visualisation_keeps_geographies_separate(self):
        volumes = build_request_volume_chart(self.requests)
        self.assertEqual(len(volumes), 12)
        self.assertNotIn(2025, volumes["year"].tolist())
        self.assertEqual(set(volumes["geography"]), {"Hampshire", "England"})
        england_2024 = volumes[
            (volumes["year"] == 2024) & (volumes["geography"] == "England")
        ].iloc[0]
        self.assertEqual(england_2024["requests"], 154489)

    def test_timeliness_trend_visualisation_uses_published_rates(self):
        rates = build_timeliness_trend(self.comparison)
        self.assertEqual(len(rates), 12)
        hampshire_2024 = rates[
            (rates["year"] == 2024) & (rates["geography"] == "Hampshire")
        ].iloc[0]
        self.assertAlmostEqual(hampshire_2024["percent_within_20_weeks"], 41.0)

    def test_timeliness_gap_visualisation_is_hampshire_minus_england(self):
        gap = build_timeliness_gap(self.comparison)
        self.assertEqual(len(gap), 6)
        gap_2024 = gap[gap["year"] == 2024].iloc[0]
        self.assertAlmostEqual(gap_2024["Gap (percentage points)"], -4.9)

    def test_timing_band_visualisation_uses_only_2023_and_2024(self):
        bands = build_timing_bands(self.timeliness)
        self.assertEqual(len(bands), 12)
        self.assertEqual(set(bands["year"]), {2023, 2024})
        self.assertEqual(
            set(bands["timing_band"]),
            {"Within 20 weeks", "Over 20 weeks to one year", "Over one year"},
        )
        hampshire_2024 = bands[
            (bands["year"] == 2024) & (bands["geography"] == "Hampshire")
        ].set_index("timing_band")["share"]
        self.assertAlmostEqual(hampshire_2024["Within 20 weeks"], 41.0)
        self.assertAlmostEqual(hampshire_2024["Over 20 weeks to one year"], 58.8)
        self.assertAlmostEqual(hampshire_2024["Over one year"], 0.2)

    def test_validation_summary_reports_both_cleaned_datasets(self):
        report = validation_summary(self.requests, self.timeliness)
        self.assertEqual(len(report), 2)
        self.assertTrue((report["Validation"] == "Passed").all())
        self.assertTrue((report["Duplicate annual keys"] == 0).all())

    def test_duplicate_annual_rows_are_rejected(self):
        duplicate = pd.concat(
            [self.requests_raw, self.requests_raw.iloc[[0]]],
            ignore_index=True,
        )
        with self.assertRaisesRegex(ValueError, "duplicate annual geography rows"):
            clean_requests(duplicate)

    def test_invalid_timeliness_count_is_rejected(self):
        invalid = self.timeliness_raw.copy()
        row = invalid.index[invalid["geographic_level"] == "Local authority"][0]
        invalid.loc[row, "plans_issued_within_20_weeks"] = "999999"
        with self.assertRaisesRegex(ValueError, "counts exceed plans issued"):
            clean_timeliness(invalid)


if __name__ == "__main__":
    unittest.main()
