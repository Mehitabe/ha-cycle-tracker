"""Pure calendar tests; fictional dates only."""
import importlib.util
import pathlib
import unittest
from datetime import date

path = pathlib.Path(__file__).parents[1] / "custom_components/cycle_tracker/model.py"
spec = importlib.util.spec_from_file_location("cycle_model", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

TODAY = date(2026, 12, 22)


class CalendarTests(unittest.TestCase):
    def profile(self, periods=(), **settings):
        p = m.empty_profile()
        p["periods"] = list(periods)
        p["settings"].update(settings)
        return m.validate_profile(p, TODAY)

    def test_defaults_are_private(self):
        p = self.profile()
        self.assertFalse(p["settings"]["automations"])
        self.assertFalse(p["settings"]["show_fertility"])
        self.assertFalse(p["settings"]["show_weight"])
        self.assertIsNone(m.summarize(p, TODAY)["next_period"])

    def test_one_period(self):
        p = self.profile([{"start":"2026-12-10","end":"2026-12-14"}])
        s = m.summarize(p, TODAY)
        self.assertEqual(s["cycle_day"], 13)
        self.assertEqual(s["next_period"], "2027-01-07")
        self.assertEqual(s["days_until_period"], 16)
        self.assertEqual(s["period_length"], 5)
        self.assertIsNone(s["fertile_start"])

    def test_dates_sorted_median(self):
        p = self.profile([
            {"start":"2026-12-10","end":"2026-12-13"},
            {"start":"2026-10-15","end":"2026-10-19"},
            {"start":"2026-11-12","end":"2026-11-16"}], show_fertility=True)
        s = m.summarize(p, TODAY)
        self.assertEqual(s["intervals"], [28, 28])
        self.assertEqual(s["ovulation_estimate"], "2026-12-24")
        self.assertEqual(s["fertile_start"], "2026-12-19")
        self.assertEqual(s["fertile_end"], "2026-12-25")
        self.assertEqual(s["sample_count"], 2)

    def test_half_day_cycle_median_rounds_up(self):
        p = self.profile([
            {"start":"2026-09-01","end":"2026-09-04"},
            {"start":"2026-09-25","end":"2026-09-29"},
            {"start":"2026-10-16","end":"2026-10-20"}])
        s = m.summarize(p, date(2026, 10, 25))
        self.assertEqual(s["intervals"], [24, 21])
        self.assertEqual(s["cycle_length"], 23)
        self.assertEqual(s["next_period"], "2026-11-08")

    def test_half_day_period_median_rounds_up(self):
        p = self.profile([
            {"start":"2026-09-01","end":"2026-09-04"},
            {"start":"2026-09-25","end":"2026-09-29"}])
        self.assertEqual(m.summarize(p, TODAY)["period_length"], 5)

    def test_incomplete_period_not_counted_as_duration(self):
        p = self.profile([{"start":"2026-12-20","end":None}])
        self.assertEqual(m.summarize(p, TODAY)["status"], "period")
        self.assertEqual(m.summarize(p, TODAY)["durations"], [])

    def test_overdue_never_rolls_forward(self):
        p = self.profile([{"start":"2026-10-01","end":"2026-10-05"}], show_fertility=True)
        s = m.summarize(p, TODAY)
        self.assertEqual(s["next_period"], "2026-10-29")
        self.assertEqual(s["status"], "overdue")
        self.assertLess(s["days_until_period"], 0)
        self.assertIsNone(s["ovulation_estimate"])

    def test_variation_suppresses_fertile_window(self):
        p = self.profile([{"start":"2026-10-01","end":"2026-10-05"},
                          {"start":"2026-10-25","end":"2026-10-29"},
                          {"start":"2026-12-01","end":"2026-12-05"}], show_fertility=True)
        s = m.summarize(p, TODAY)
        self.assertTrue(s["irregular_estimate"])
        self.assertIsNone(s["fertile_start"])

    def test_leap_year(self):
        p = m.empty_profile()
        p["periods"] = [{"start":"2024-02-29","end":"2024-03-04"}]
        s=m.summarize(m.validate_profile(p, TODAY),date(2024,3,1))
        self.assertEqual(s["cycle_day"],2)
        self.assertEqual(s["period_length"],5)

    def test_invalid_periods(self):
        cases = [
            [{"start":"2026-12-20","end":"2026-12-19"}],
            [{"start":"2026-12-23","end":None}],
            [{"start":"2026-12-20","end":"2026-12-23"}],
            [{"start":"2026-12-01","end":"2026-12-10"},{"start":"2026-12-10","end":"2026-12-12"}],
            [{"start":"2026-12-01","end":None},{"start":"2026-12-10","end":None}],
            [{"start":"2026-02-30","end":None}],
        ]
        for periods in cases:
            with self.subTest(periods=periods),self.assertRaises(m.InvalidProfile):
                self.profile(periods)

    def test_daily_log(self):
        p = self.profile()
        p["logs"]["2026-12-20"] = {"pain":5,"mood":"low","flow":"light",
                                   "symptoms":["cramps","cramps"],"temperature":36.572,"note":"<test>"}
        l=m.validate_profile(p,TODAY)["logs"]["2026-12-20"]
        self.assertEqual(l["symptoms"],["cramps"])
        self.assertEqual(l["temperature"],36.572)
        self.assertEqual(l["note"],"<test>")
        self.assertIsNone(l["weight_kg"])

    def test_weight_is_optional_and_independent_of_predictions(self):
        p = self.profile([{"start":"2026-12-10","end":"2026-12-14"}])
        before = m.summarize(p, TODAY)
        p["settings"]["show_weight"] = True
        p["logs"]["2026-12-20"] = {"weight_kg": 63.456}
        clean = m.validate_profile(p, TODAY)
        self.assertEqual(clean["logs"]["2026-12-20"]["weight_kg"], 63.456)
        self.assertTrue(clean["settings"]["show_weight"])
        self.assertEqual(m.summarize(clean, TODAY), before)
        clean["settings"]["show_weight"] = False
        hidden = m.validate_profile(clean, TODAY)
        self.assertEqual(hidden["logs"]["2026-12-20"]["weight_kg"], 63.456)
        hidden["logs"]["2026-12-20"]["weight_kg"] = None
        self.assertIsNone(m.validate_profile(hidden, TODAY)["logs"]["2026-12-20"]["weight_kg"])

    def test_legacy_profile_defaults_to_hidden_weight(self):
        p = m.empty_profile()
        del p["settings"]["weight_unit"]
        del p["settings"]["show_weight"]
        p["logs"]["2026-12-20"] = {"pain": 1}
        clean = m.validate_profile(p, TODAY)
        self.assertFalse(clean["settings"]["show_weight"])
        self.assertEqual(clean["settings"]["weight_unit"], "kg")
        self.assertIsNone(clean["logs"]["2026-12-20"]["weight_kg"])

    def test_weight_unit_and_canonical_precision(self):
        p = self.profile(weight_unit="lb")
        p["logs"]["2026-12-20"] = {"weight_kg": 141.23 * 0.45359237}
        clean = m.validate_profile(p, TODAY)
        self.assertEqual(clean["settings"]["weight_unit"], "lb")
        measurement = clean["logs"]["2026-12-20"]["weight_kg"]
        self.assertAlmostEqual(measurement / 0.45359237, 141.23, places=2)
        clean["settings"]["weight_unit"] = "kg"
        self.assertEqual(m.validate_profile(clean, TODAY)["logs"]["2026-12-20"]["weight_kg"], measurement)
        for value in (None, True, 1, [], {}, "lbs", "stone"):
            with self.subTest(value=value), self.assertRaises(m.InvalidProfile):
                self.profile(weight_unit=value)

    def test_temperature_units_and_precision(self):
        p = self.profile(weight_unit="kg", temperature_unit="f")
        p["logs"]["2026-12-20"] = {"temperature": (98.17 - 32) * 5 / 9}
        clean = m.validate_profile(p, TODAY)
        self.assertEqual(clean["settings"]["temperature_unit"], "f")
        self.assertEqual(clean["settings"]["weight_unit"], "kg")
        measurement = clean["logs"]["2026-12-20"]["temperature"]
        self.assertAlmostEqual(measurement * 9 / 5 + 32, 98.17, places=2)
        clean["settings"]["temperature_unit"] = "c"
        self.assertEqual(m.validate_profile(clean, TODAY)["logs"]["2026-12-20"]["temperature"], measurement)
        del clean["settings"]["temperature_unit"]
        self.assertEqual(m.validate_profile(clean, TODAY)["settings"]["temperature_unit"], "c")
        for value in (None, True, 1, [], {}, "kelvin", "F"):
            with self.subTest(value=value), self.assertRaises(m.InvalidProfile):
                self.profile(temperature_unit=value)
        for value in (30, 45, None):
            p["logs"]["2026-12-20"]["temperature"] = value
            self.assertEqual(m.validate_profile(p, TODAY)["logs"]["2026-12-20"]["temperature"], value)
        for value in (29.99, 45.01, True, "36.5", float("inf"), float("nan")):
            with self.subTest(value=value), self.assertRaises(m.InvalidProfile):
                p["logs"]["2026-12-20"]["temperature"] = value
                m.validate_profile(p, TODAY)

    def test_invalid_weight(self):
        for value in (0, -1, 1000.01, True, "65", [], float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(m.InvalidProfile):
                p = m.empty_profile()
                p["logs"]["2026-12-20"] = {"weight_kg": value}
                m.validate_profile(p, TODAY)
        for value in (0, 1, "true", None):
            with self.subTest(value=value), self.assertRaises(m.InvalidProfile):
                self.profile([], show_weight=value)

    def test_future_and_malformed_logs(self):
        for day,item in [("2026-12-23",{}),("2026-12-22",{"flow":[]}),
                         ("2026-12-22",{"pain":11}),("2026-12-22",{"temperature":float("nan")}),
                         ("2026-12-22",{"note":"x"*401}),("2026-12-22",{"symptoms":[{}]})]:
            with self.subTest(day=day,item=item),self.assertRaises(m.InvalidProfile):
                p=m.empty_profile()
                p["logs"][day]=item
                m.validate_profile(p,TODAY)

    def test_invalid_settings(self):
        for value in (0,121,True,"28"):
            with self.assertRaises(m.InvalidProfile):
                self.profile([],cycle_length=value)

    def test_only_recent_intervals(self):
        p=self.profile([{"start":f"2026-{month:02d}-01","end":f"2026-{month:02d}-05"} for month in range(1,13)])
        self.assertEqual(m.summarize(p,TODAY)["sample_count"],6)


if __name__=="__main__":
    unittest.main()
