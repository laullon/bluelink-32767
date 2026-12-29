import io
import json
import unittest
from contextlib import redirect_stdout

from check import SAMPLE, parse, report


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(SAMPLE.read_text())
        self.row = self.payload["content"][0]

    def test_sample(self):
        trips = parse(self.payload)
        long = [t for t in trips if t.km > 200]
        self.assertEqual((len(trips), len(long)), (21, 8))
        self.assertEqual([t for t in trips if t.motor == 32767], long)
        self.assertEqual(sum(t.total for t in long), 274579)
        self.assertEqual(sum(t.regen for t in long), 54067)
        self.assertTrue(all(t.difference == 0 for t in trips))
        self.assertEqual(min(t.motor for t in trips), -8)

    def test_detect_mismatch_and_preserve_values_above_limit(self):
        self.row["evEnergyUsage"]["motorConsumption"] = 32768
        trip, = parse({"data": {"content": [self.row]}})
        self.assertEqual(trip.motor, 32768)
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(report([trip]), 1)
        self.assertIn("delta != 0   1/1", output.getvalue())
        self.assertNotIn(" *", output.getvalue())

    def test_invalid_or_empty_input(self):
        for bad in [None, {}, {"content": []}, {"content": [None]}, {"content": [{}]}]:
            with self.assertRaises(ValueError):
                parse(bad)
        for value in (None, True, "32767", 32767.5):
            self.row["evEnergyUsage"]["motorConsumption"] = value
            with self.assertRaises(ValueError):
                parse(self.payload)

    def test_boundary_and_regen(self):
        self.row["drvDist"] = 200
        self.row["evEnergyUsage"].update(motorConsumption=32767,
                                         totalPowerConsumption=32777, regenPower=42)
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(report(parse({"content": [self.row]})), 0)
        self.assertIn("<= 200 km   1/1", output.getvalue())


if __name__ == "__main__":
    unittest.main()
