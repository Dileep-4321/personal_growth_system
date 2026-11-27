import os
import tempfile
import unittest
from datetime import date, timedelta

import database.database as db_module
import services.ml_model as ml_module
from services.analytics import calculate_averages, calculate_growth_scores
from services.goals import analyze_goal, generate_goal_summary


class PersonalGrowthSmokeTests(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_path = db_module.SQLITE_DATABASE_PATH
        self._orig_url = db_module.DATABASE_URL
        self._orig_model_path = ml_module.MODEL_PATH
        db_module.DATABASE_URL = None
        db_module.SQLITE_DATABASE_PATH = os.path.join(self._tmpdir.name, "test.db")
        ml_module.MODEL_PATH = os.path.join(self._tmpdir.name, "test_model.pkl")
        db_module.create_tables()

        import app as app_module

        self.client = app_module.app.test_client()

    def tearDown(self):
        db_module.SQLITE_DATABASE_PATH = self._orig_path
        db_module.DATABASE_URL = self._orig_url
        ml_module.MODEL_PATH = self._orig_model_path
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

    def test_daily_checkin_valid_and_invalid_post(self):
        bad_resp = self.client.post("/daily-checkin", data={"date": "2026-11-27", "study_hours": "not-a-number"})
        self.assertEqual(bad_resp.status_code, 400)

        ok_resp = self.client.post(
            "/daily-checkin",
            data={
                "date": "2026-11-27",
                "study_hours": "5.0",
                "exercise_minutes": "35",
                "water_liters": "2.5",
                "sleep_hours": "7.5",
                "screen_time_hours": "3.0",
                "reading_minutes": "25",
                "mood": "8",
                "energy": "8",
                "reflection": "Verified check-in",
            },
        )
        self.assertEqual(ok_resp.status_code, 302)
        conn = db_module.get_db_connection()
        row = conn.execute("SELECT date, study_hours, reflection FROM daily_activities").fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row["date"], "2026-11-27")
        self.assertEqual(row["reflection"], "Verified check-in")
        records_resp = self.client.get("/records")
        self.assertEqual(records_resp.status_code, 200)
        self.assertIn(b"2026-11-27", records_resp.data)

    def test_goal_create_and_delete_roundtrip(self):
        create_resp = self.client.post("/goals", data={"goal_type": "study", "target_value": "5", "period": "daily"})
        self.assertEqual(create_resp.status_code, 302)

        conn = db_module.get_db_connection()
        rows = conn.execute("SELECT id, goal_type FROM goals").fetchall()
        conn.close()
        self.assertEqual(len(rows), 1)
        goal_id = rows[0]["id"]

        del_resp = self.client.post(f"/goals/delete/{goal_id}")
        self.assertEqual(del_resp.status_code, 302)

        conn = db_module.get_db_connection()
        remaining = conn.execute("SELECT id FROM goals").fetchall()
        conn.close()
        self.assertEqual(len(remaining), 0)

    def test_ml_pipeline_requires_min_records_then_trains_and_predicts(self):
        early = ml_module.train_model()
        self.assertFalse(early["success"])

        conn = db_module.get_db_connection()
        today = date.today()
        for i in range(12):
            d = (today - timedelta(days=12 - i)).isoformat()
            sleep = 6.5 + (i % 4) * 0.5
            exercise = 20 + (i % 5) * 10
            screen = 5.0 - (i % 4) * 0.5
            mood = 6 + (i % 4)
            energy = 6 + (i % 4)
            study = round(2.5 + 0.4 * (sleep - 6) + 0.03 * exercise - 0.2 * (screen - 3), 2)
            conn.execute(
                """INSERT INTO daily_activities
                   (date, study_hours, exercise_minutes, water_glasses, sleep_hours,
                    screen_time_hours, reading_minutes, mood, energy, reflection)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (d, study, exercise, 8.0, sleep, screen, 25, mood, energy, "seed"),
            )
        conn.commit()
        conn.close()

        result = ml_module.train_model()
        self.assertTrue(result["success"])
        self.assertIn(result["model"], {"Linear Regression", "Ridge Regression", "Random Forest"})
        pred = ml_module.predict_study_hours(7.5, 35, 3.0, 8, 8)
        self.assertIsNotNone(pred)
        self.assertGreaterEqual(pred, 0.0)
        self.assertLessEqual(pred, 24.0)


if __name__ == "__main__":
    unittest.main()
