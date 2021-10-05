"""
Check that each teleoperation node publishes the commands it documents.

The real node files are executed - not a copy of their logic - against the ROS
stub in tests/fake_ros, typing the keys and reading back every message that was
published. No ROS installation and no simulator are needed.

    python3 tests/verify.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from harness import groups, run_node

JOINT_ZERO = (0, 0, 0, 0)
TWIST_ZERO = (0.0, 0.0)


CASES = [
    {
        "name": "Teleop 1 - user-defined keys",
        "script": "teleop/teleop_custom_keys.py",
        "keys": ["f\n", "b\n", "r\n", "l\n", "q\n", "f", "b", "r", "l"],
        "settle": 5.0,
        "group_size": 4,
        "header": "published (rb, lb, rf, lf)",
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (-5, -5, -5, -5), (5, 5, 5, 5)],
        "describe": ["forward", "backward", "turn right", "turn left"],
    },
    {
        "name": "Teleop 1 - earlier revision",
        "script": "teleop/teleopsahayak.py",
        "keys": ["f\n", "b\n", "r\n", "l\n", "q\n", "f", "b", "r", "l"],
        "settle": 5.0,
        "group_size": 4,
        "header": "published (rb, lb, rf, lf)",
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (-2, -2, -2, -2), (2, 2, 2, 2)],
        "describe": ["forward", "backward", "turn right", "turn left"],
    },
    {
        "name": "Teleop 2 - hard-coded W/A/S/D",
        "script": "teleop/teleop_wasd.py",
        "keys": ["w", "s", "a", "d", "x"],
        "settle": 6.0,
        "group_size": 4,
        "header": "published (rb, lb, rf, lf)",
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (5, 5, 5, 5), (-5, -5, -5, -5), JOINT_ZERO],
        "describe": ["w", "s", "a", "d", "other"],
    },
    {
        "name": "Teleop 3 - turtlesim",
        "script": "teleop/turtlesim_teleop.py",
        "keys": ["w", "s", "a", "d", "x"],
        "settle": 4.0,
        "group_size": 1,
        "header": "published (linear.x, angular.z)",
        "expect": [(2.0, 0.0), (-2.0, 0.0), (0.0, 1.5), (0.0, -1.5), TWIST_ZERO],
        "describe": ["w", "s", "a", "d", "other"],
    },
]


def collect(case, events):
    """Turn recorded publishes into one tuple per commanded motion."""
    if case["group_size"] == 1:
        values = [e["data"] for e in events if e.get("event") == "publish"]
        return [tuple(v) if isinstance(v, list) else (v,) for v in values]
    return groups(events, case["group_size"])


def format_command(value):
    return "(" + ", ".join(str(v) for v in value) + ")"


def run_case(case):
    events, elapsed = run_node(case["script"], case["keys"], settle=case["settle"])
    observed = collect(case, events)
    expected = case["expect"][:len(case["describe"])]
    got = observed[:len(expected)]
    return {
        "case": case,
        "got": got,
        "expected": expected,
        "ok": got == expected,
        "elapsed": elapsed,
    }


def main():
    results = [run_case(case) for case in CASES]

    print("Teleoperation nodes - commands published when keys are pressed")
    print("node scripts run directly against a stubbed ROS, no simulator required")
    print()

    failures = 0
    for result in results:
        case = result["case"]
        print("  %s  (%s)" % (case["name"], case["script"]))
        print("    %-10s %-30s %s" % ("key", case["header"], "result"))
        print("    " + "-" * 60)
        for index, label in enumerate(case["describe"]):
            expected = result["expected"][index]
            actual = result["got"][index] if index < len(result["got"]) else None
            ok = actual == expected
            if not ok:
                failures += 1
            shown = format_command(actual) if actual is not None else "-"
            print("    %-10s %-30s %s" % (label, shown, "ok" if ok else "MISMATCH"))
        print()

    print("  " + "-" * 60)
    for result in results:
        if result["ok"]:
            print("  PASS  %s" % result["case"]["name"])
        else:
            failures += 1
            print("  FAIL  %s" % result["case"]["name"])
            print("        expected %s" % (result["expected"],))
            print("        observed %s" % (result["got"],))

    total = sum(len(r["case"]["describe"]) for r in results)
    print()
    print("  %d commands checked across %d scripts, %d failure(s)"
          % (total, len(results), failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
