import os
import tempfile
import unittest

import database.database as db_module
from services.analytics import calculate_averages, calculate_growth_scores
from services.goals import analyze_goal, generate_goal_summary


class PersonalGrowthSmokeTests(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_path = db_module.SQLITE_DATABASE_PATH
        self._orig_url = db_module.DATABASE_URL
        db_module.DATABASE_URL = None
        db_module.SQLITE_DATABASE_PATH = os.path.join(self._tmpdir.name, "test.db")
        db_module.create_tables()

        import app as app_module

        self.client = app_module.app.test_client()

    def tearDown(self):
        db_module.SQLITE_DATABASE_PATH = self._orig_path
        db_module.DATABASE_URL = self._orig_url
        self._tmpdir.cleanup()

    def test_routes_render_ok(self):
        for route in ["/", "/daily-checkin", "/dashboard", "/records", "/prediction-history", "/goals", "/coach"]:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200, f"Route {route} failed")

    def test_analytics_and_goal_scoring(self):
        sample = [
            {
                "date": "2026-08-29",
                "study_hours": 4.0,
                "exercise_minutes": 30.0,
                "water_glasses": 8.0,
                "sleep_hours": 8.0,
                "screen_time_hours": 3.0,
                "reading_minutes": 30.0,
                "mood": 8.0,
                "energy": 8.0,
            }
        ]
        averages = calculate_averages(sample)
        self.assertEqual(averages["study"], 4.0)
        scores = calculate_growth_scores(sample)
        self.assertGreater(scores["overall"], 0)
        self.assertLessEqual(scores["overall"], 100)

        analyzed = analyze_goal({"goal_type": "study", "target_value": 6, "current_value": 5.5, "progress": 91.7})
        self.assertEqual(analyzed["status"], "Excellent")
        summary = generate_goal_summary([analyzed])
        self.assertEqual(summary["total"], 1)
        self.assertEqual(summary["excellent"], 1)


if __name__ == "__main__":
    unittest.main()
