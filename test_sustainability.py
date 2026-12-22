import unittest
from services.sustainability import build_sustainability_summary, build_seven_day_plan

class SustainabilityTests(unittest.TestCase):
    def test_daily_target_and_empty_week(self):
        result = build_sustainability_summary([], 62)
        self.assertGreater(result["daily_target_kg"], 0)
        self.assertEqual(result["weekly_total_kg"], 0)
        self.assertIsNone(result["weekly_change_percent"])

    def test_seven_day_plan_has_seven_tasks(self):
        self.assertEqual(len(build_seven_day_plan("transport")), 7)
        self.assertEqual(len(build_seven_day_plan("food")), 7)
        self.assertEqual(len(build_seven_day_plan("energy")), 7)

if __name__ == "__main__":
    unittest.main()
