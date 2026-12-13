import os
import sys
import json
import sqlite3
import tempfile
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from engine.naukri_daily_activity import parse_experience_range, score_naukri_job
from engine.linkedin_profile_updater import load_optimized_sections
from engine.daily_health_audit import evaluate_audit_actions, summarize_today_logs
from engine import application_tracker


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

    def test_add_job_preserves_applied_status_and_currency(self):
        orig_db = application_tracker.DB_PATH
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_db = os.path.join(tmpdir, "test_apps.db")
            application_tracker.DB_PATH = tmp_db
            try:
                application_tracker.add_job({
                    "id": "naukri_test_1",
                    "title": "Qliksense Developer",
                    "company": "TestCorp",
                    "location": "Hyderabad",
                    "region": "India",
                    "url": "https://www.naukri.com/job-listings-test-1",
                    "currency": "INR",
                    "job_type": "Naukri Recommended",
                    "status": "Applied",
                    "source": "Naukri Recommended",
                })
                conn = sqlite3.connect(tmp_db)
                row = conn.execute("SELECT status, currency, job_type, applied_date FROM applications WHERE id='naukri_test_1'").fetchone()
                conn.close()
                self.assertEqual(row[0], "Applied")
                self.assertEqual(row[1], "INR")
                self.assertEqual(row[2], "Naukri Recommended")
                self.assertIsNotNone(row[3])
            finally:
                application_tracker.DB_PATH = orig_db

    def test_health_audit_action_evaluation_and_log_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            nk_log = os.path.join(tmpdir, "naukri.log")
            tr_log = os.path.join(tmpdir, "triad.log")
            st_file = os.path.join(tmpdir, "state.json")
            db_file = os.path.join(tmpdir, "apps.db")

            with open(nk_log, "w", encoding="utf-8") as f:
                f.write("2026-12-13 09:15:17,720 [INFO] ✅ Re-uploaded resume PDF: Pradeep.pdf\n")
                f.write("2026-12-13 09:15:27,304 [INFO] ✅ Refreshed Naukri Resume Headline.\n")
            with open(tr_log, "w", encoding="utf-8") as f:
                f.write("2026-12-13 09:06:50,077 [INFO] 🎉 ALL 3 DAILY TASKS COMPLETED\n")
            with open(st_file, "w", encoding="utf-8") as f:
                json.dump({"total_sent": 553, "daily_counts": {"2026-12-13": 15}}, f)

            summary = summarize_today_logs("2026-12-13", nk_log, tr_log, st_file, db_file)
            self.assertTrue(summary["naukri"]["resume_refreshed_today"])
            self.assertTrue(summary["linkedin"]["triad_completed_today"])
            self.assertEqual(summary["linkedin"]["outreach_sent_today"], 15)
            self.assertEqual(evaluate_audit_actions(summary, naukri_ok=True, linkedin_ok=True), [])

            summary["naukri"]["resume_refreshed_today"] = False
            summary["linkedin"]["outreach_sent_today"] = 0
            self.assertEqual(
                evaluate_audit_actions(summary, naukri_ok=True, linkedin_ok=True),
                ["catchup_naukri", "catchup_outreach"],
            )
            self.assertEqual(
                evaluate_audit_actions(summary, naukri_ok=False, linkedin_ok=False),
                ["alert_naukri_reauth", "alert_linkedin_reauth"],
            )


if __name__ == "__main__":
    unittest.main()
