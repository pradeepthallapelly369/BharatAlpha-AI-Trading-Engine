import os
import sys
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from engine.naukri_daily_activity import parse_experience_range, score_naukri_job
from engine.linkedin_profile_updater import load_optimized_sections


class TestNaukriAndLinkedInDaily(unittest.TestCase):
    def test_parse_experience_range_variants(self):
        self.assertEqual(parse_experience_range("6-10 Yrs"), (6.0, 10.0))
        self.assertEqual(parse_experience_range("8 - 10 years"), (8.0, 10.0))
        self.assertEqual(parse_experience_range("5+ Yrs"), (5.0, 8.0))
        self.assertIsNone(parse_experience_range("Not disclosed"))

    def test_score_naukri_job_matches_bi_and_data_roles(self):
        score, matched, reason = score_naukri_job(
            title="Hiring BI (Qlik & power BI)",
            skills_text="QlikView Qlik Power BI Business Intelligence",
            exp_text="8-10 Yrs",
        )
        self.assertIsNone(reason)
        self.assertGreaterEqual(score, 55)
        self.assertTrue("qlik" in matched or "qlikview" in matched)
        self.assertIn("power bi", matched)

    def test_score_naukri_job_rejects_excessive_experience(self):
        score, matched, reason = score_naukri_job(
            title="Gap Architect",
            skills_text="Qlik Power BI Databricks",
            exp_text="18-24 Yrs",
        )
        self.assertEqual(score, 0)
        self.assertIsNotNone(reason)
        self.assertIn("exceeds", reason.lower())

    def test_score_naukri_job_rejects_unrelated_skills(self):
        score, matched, reason = score_naukri_job(
            title="Senior PHP Laravel Developer",
            skills_text="PHP Laravel MySQL Vue.js",
            exp_text="5-8 Yrs",
        )
        self.assertEqual(matched, [])
        self.assertIsNotNone(reason)

    def test_linkedin_profile_sections_parse(self):
        h_a, about_a = load_optimized_sections("A")
        h_b, _ = load_optimized_sections("B")
        self.assertIn("Qlik Sense", h_a)
        self.assertIn("Databricks", h_b)
        self.assertTrue("Pradeep" in about_a or "Qlik Sense" in about_a)


if __name__ == "__main__":
    unittest.main()
