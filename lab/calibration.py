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


def contains(parent, *children):
    """Only add disjoint intervals. Allow 1 ns for float conversion, never for caps."""
    require(sum(measured(v) for v in children) <= measured(parent) + 1e-9, "clock containment")


def worker_rss(value):
    require(type(value) is int and 0 <= value * 1024 <= 536870912, "worker RSS")


def generation(manifest, worker):
    """Both generation workers return the very same mapping written to disk."""
    entry = manifest["generation"]
    equal(entry, {k: worker[k] for k in entry}, "generation copy")
    require(measured(entry["wall_seconds"]) <= 55, "generation deadline")
    worker_rss(entry["max_rss_kib"])


def check(sid, report, outer_seconds=None):
    # The fixed weights below are sums over the *registered* V1 worklists.
    # They validate the timing model, never determine any mathematical value.
    steps = report.get("measurements", report.get("steps"))
    joint = report.get("joint_seconds", report.get("joint_wall_seconds"))
    require(report["status"] == "PASS" and report.get("complete", True) is True, "incomplete")
    if outer_seconds is not None:
        contains(outer_seconds, joint)
    pilot = steps[0]["result"]
    elapsed = pilot.get("wall_seconds", pilot.get("seconds"))
    estimate = pilot.get("projected_formal_seconds", pilot.get("projected_joint_seconds"))
    times = []
    for step in steps:
        result = step["result"]
        outer = step.get("seconds", step.get("wall_seconds"))
        clock = result["generation"] if sid == "r3-001" and "generation" in result else result
        inner = measured(clock["seconds"] if "seconds" in clock else clock["wall_seconds"])
        if clock is not result:
            require(inner <= 55, "generation deadline")
        duration = measured(inner if outer is None else outer)
        contains(duration, inner)
        times.append(duration)
    contains(joint, *times)
    if sid == "r3-001":
        # The launcher samples the final checker budget between workers 3 and 4,
        # subtracting a 100 ms reserve. Neither startup nor teardown is a child.
        remaining = measured(float(steps[3]["command"][4]))
        require(0 < remaining < 60, "checker budget")
        spent = 60 - 0.1 - remaining
        contains(spent, *times[:3])
        contains(joint, spent, times[3])
        for worker, limit in ((steps[1], 55), (steps[3], remaining)):
            require(measured(worker["result"]["wall_seconds"]) <= limit, "checker deadline")
        c = report["calibration"]
        equal(c["generation"], pilot["generation"], "pilot generation")
        equal(c["independent_check"], steps[1]["result"], "pilot verification")
        equal(c["active_wall_seconds"], sum(times[:2]), "pilot clock")
        estimate = c["projected_main_seconds_with_1_5_margin_plus_signed_reserve"]
        expected = c["active_wall_seconds"] * 40 * 1.5 + 8
    elif sid == "r3-002":
        rows = pilot["families"]
        contains(elapsed, *(v["wall_seconds"] for v in rows))
        require(times[1] <= 55, "worker budget")
        rate = max(v["wall_seconds"] / v["M"] ** 2 for v in rows if v["M"] >= 81)
        expected = 1.5 * (rate * 3891300 + 35088 * 0.00005)
    elif sid == "r3-003":
        rows = pilot["values"]
        contains(elapsed, *(v["seconds"] for v in rows))
        rate = max(v["seconds"] / max(1, v["cells"] * v["M"]) for v in rows)
        expected = rate * pilot["coarse_one_image_per_modulus_cell_scan_upper"]
        estimate = pilot["seconds_at_slowest_pilot_rate_for_that_proxy"]
    elif sid == "r3-004":
        rows = pilot["values"]
        contains(elapsed, *(v["joint_seconds"] for v in rows))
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
            return measured(v["generation_seconds"]) + measured(v["independent_seconds"])

        contains(elapsed, *map(duration_of, rows))
        rate = duration_of(rows[-1]) / rows[-1]["units"]
        overhead = max(0, max(duration_of(v) - rate * v["units"] for v in rows))
        expected = 3 + 1.25 * (rate * 186194534 + overhead * 42)
    gate(sid, elapsed, estimate, joint)
    equal(estimate, expected, "pilot estimate")
