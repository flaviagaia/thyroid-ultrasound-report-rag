from __future__ import annotations

import unittest

from src.pipeline import ThyroidUltrasoundReportRAGPipeline
from src.tirads import calculate_tirads_points, points_to_category, recommendation_from_category


class ThyroidUltrasoundReportRAGTests(unittest.TestCase):
    def setUp(self) -> None:
        self.pipeline = ThyroidUltrasoundReportRAGPipeline()

    def test_tirads_scoring_high_risk_case(self) -> None:
        points = calculate_tirads_points(
            composition="solid_or_almost_solid",
            echogenicity="very_hypoechoic",
            shape="taller_than_wide",
            margin="lobulated_or_irregular",
            echogenic_foci="punctate_echogenic_foci",
        )
        self.assertEqual(points, 13)
        self.assertEqual(points_to_category(points), "TR5")

    def test_recommendation_threshold_logic(self) -> None:
        recommendation = recommendation_from_category("TR4", 12)
        self.assertIn("follow-up", recommendation)

    def test_pipeline_returns_tr5_for_suspicious_case(self) -> None:
        result = self.pipeline.run(
            indication="Palpable thyroid nodule",
            laterality="right",
            location="mid pole",
            max_size_mm=22,
            composition="solid_or_almost_solid",
            echogenicity="hypoechoic",
            shape="wider_than_tall",
            margin="smooth_or_ill_defined",
            echogenic_foci="punctate_echogenic_foci",
        )
        self.assertEqual(result["tirads_category"], "TR5")
        self.assertIn("TR5", result["draft_report"]["impression"])
        self.assertGreaterEqual(result["retrieved_count"], 1)

    def test_pipeline_rejects_invalid_feature_values(self) -> None:
        with self.assertRaises(ValueError):
            self.pipeline.run(
                indication="Palpable thyroid nodule",
                laterality="right",
                location="mid pole",
                max_size_mm=22,
                composition="invalid_value",
                echogenicity="hypoechoic",
                shape="wider_than_tall",
                margin="smooth_or_ill_defined",
                echogenic_foci="punctate_echogenic_foci",
            )


if __name__ == "__main__":
    unittest.main()
