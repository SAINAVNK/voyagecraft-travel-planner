"""Unit tests for VoyageCraft pricing engine and SQLite schema."""

import unittest
from backend.pricing import calculate_trip_estimate
from backend.database import init_db, get_connection


class TestPricingEngine(unittest.TestCase):
    def test_student_group_discount_and_gst(self):
        result = calculate_trip_estimate(
            duration_days=4,
            travelers_count=6,
            transport_mode="Train",
            stay_tier="Hostel",
            season="Winter",
            activities_cost_per_person=1500,
            is_student_group=True,
        )
        # 6 travelers -> 3 rooms * 3 nights * 1200 = 10800
        self.assertEqual(result["rooms_needed"], 3)
        self.assertEqual(result["stay_total"], 10800.0)
        # Transport: 6 * 2200 = 13200
        self.assertEqual(result["transport_total"], 13200.0)
        # Activities: 6 * 1500 = 9000
        self.assertEqual(result["activities_total"], 9000.0)
        self.assertEqual(result["discount_label"], "Student Tour Group (12%)")
        self.assertGreater(result["grand_total"], 0)

    def test_monsoon_off_peak_reduction(self):
        result = calculate_trip_estimate(
            duration_days=3,
            travelers_count=2,
            transport_mode="Bus",
            stay_tier="3-Star",
            season="Monsoon",
            activities_cost_per_person=500,
            is_student_group=False,
        )
        self.assertLess(result["season_adjustment"], 0)
        self.assertEqual(result["discount_amount"], 0.0)


class TestDatabaseInitialization(unittest.TestCase):
    def test_seed_data_loaded(self):
        init_db()
        with get_connection() as conn:
            pkg_count = conn.execute("SELECT COUNT(*) FROM packages").fetchone()[0]
            user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        self.assertGreaterEqual(pkg_count, 8)
        self.assertGreaterEqual(user_count, 2)


if __name__ == "__main__":
    unittest.main()
