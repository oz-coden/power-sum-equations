import unittest

from lab.calibration import check, contains


class Clocks(unittest.TestCase):
    def report(self):
        def generation(t):
            return dict(generation=dict(wall_seconds=t))

        steps = [
            dict(result=generation(0.1), wall_seconds=0.25),
            dict(result=dict(wall_seconds=0.2), wall_seconds=0.25),
            dict(result=generation(55), wall_seconds=55),
            dict(result=dict(wall_seconds=4), wall_seconds=4.5, command=["", "", "", "", "4.4"]),
        ]
        return dict(
            status="PASS",
            measurements=steps,
            joint_wall_seconds=60,
            calibration=dict(
                generation=steps[0]["result"]["generation"],
                independent_check=steps[1]["result"],
                active_wall_seconds=0.5,
                projected_main_seconds_with_1_5_margin_plus_signed_reserve=38.0,
            ),
        )

    def test_interval_types(self):
        contains(0.3, 0.1, 0.2)
        for overlap in [0.75, 0.8]:
            contains(1, overlap)
        for values in [
            (1, 0.75, 0.8),
            (1, 1.000001),
            (1, -1),
            (1, True),
            (1, "0"),
            (float("inf"), 0),
            (1, float("nan")),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                contains(*values)

    def test_remaining(self):
        check("r3-001", self.report(), 60)
        for bad in ["4.399", "4.401", "nan", "inf", "-1"]:
            report = self.report()
            report["measurements"][3]["command"][4] = bad
            with self.assertRaises(ValueError):
                check("r3-001", report, 61)

    def test_nested(self):
        for index, seconds in [(0, 0.3), (2, 55.0000000001), (2, 56)]:
            report = self.report()
            report["measurements"][index]["result"]["generation"]["wall_seconds"] = seconds
            with self.assertRaises(ValueError):
                check("r3-001", report)
        with self.assertRaises(ValueError):
            check("r3-001", self.report(), 59.9)
        with self.assertRaises(ValueError):
            check("r3-001", dict(self.report(), complete=False))
