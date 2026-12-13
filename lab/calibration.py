"""Publication gates for the immutable R3 plans. Invoked on launch and replay."""

from .archive import require
from .tables import equal, measured

# Pilot elapsed cap, estimate cap, inclusive comparison. R3-003's proxy
# extrapolation is descriptive only and has no prediction veto.
GATES = {
    "r3-001": (None, 55, True),
    "r3-002": (5, 55, True),
    "r3-003": (3, None, True),
    "r3-004": (5, 50, True),
    "r3-005": (5, 50, False),
}


def gate(sid, elapsed, prediction, joint):
    cap, forecast, inclusive = GATES[sid]
    for value, limit in ((elapsed, cap), (prediction, forecast)):
        if limit is not None:
            observed = measured(value)
            require(observed <= limit if inclusive else observed < limit, "calibration stop")
    value = measured(joint)
    require(value <= 60 if sid in {"r3-001", "r3-002"} else value < 60, "joint deadline")


def check(sid, report):
    # The fixed weights below are sums over the *registered* V1 worklists.
    # They validate the timing model, never determine any mathematical value.
    steps = report.get("measurements", report.get("steps"))
    joint = report.get("joint_seconds", report.get("joint_wall_seconds"))
    pilot = steps[0]["result"]
    elapsed = pilot.get("wall_seconds", pilot.get("seconds"))
    estimate = pilot.get("projected_formal_seconds", pilot.get("projected_joint_seconds"))
    times = []
    for step in steps:
        result = step["result"]
        outer = step.get("seconds", step.get("wall_seconds"))
        inner = result.get("seconds", result.get("wall_seconds", 0))
        duration = measured(inner if outer is None else outer)
        require(measured(inner) <= duration, "worker clock")
        times.append(duration)
    require(sum(times) <= measured(joint), "step duration")
    if sid == "r3-001":
        c = report["calibration"]
        equal(c["generation"], pilot["generation"], "pilot generation")
        equal(c["independent_check"], steps[1]["result"], "pilot verification")
        equal(c["active_wall_seconds"], sum(times[:2]), "pilot clock")
        estimate = c["projected_main_seconds_with_1_5_margin_plus_signed_reserve"]
        expected = c["active_wall_seconds"] * 40 * 1.5 + 8
    elif sid == "r3-002":
        rows = pilot["families"]
        require(sum(v["wall_seconds"] for v in rows) <= elapsed and times[1] <= 55, "worker budget")
        rate = max(v["wall_seconds"] / v["M"] ** 2 for v in rows if v["M"] >= 81)
        expected = 1.5 * (rate * 3891300 + 35088 * 0.00005)
    elif sid == "r3-003":
        require(sum(v["seconds"] for v in pilot["values"]) <= elapsed, "pilot clock")
        expected = None
    elif sid == "r3-004":
        rows = pilot["values"]
        require(sum(v["joint_seconds"] for v in rows) <= elapsed, "pilot clock")
        expected = (
            1.5
            * (
                rows[1]["joint_seconds"] / rows[1]["units"] * 59836680
                + rows[2]["joint_seconds"] * 7
            )
            + 3
        )
    else:
        rows = pilot["calibration"]

        def duration_of(v):
            return v["generation_seconds"] + v["independent_seconds"]

        require(sum(map(duration_of, rows)) <= elapsed, "pilot clock")
        rate = duration_of(rows[-1]) / rows[-1]["units"]
        overhead = max(0, max(duration_of(v) - rate * v["units"] for v in rows))
        expected = 3 + 1.25 * (rate * 186194534 + overhead * 42)
    gate(sid, elapsed, estimate, joint)
    equal(estimate, expected, "pilot estimate")
