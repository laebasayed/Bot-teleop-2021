"""
Check that each teleoperation node publishes the velocities it documents.

This runs the real node files - not a copy of their logic - against the ROS stub
in tests/fake_ros, types the keys, and reads back every message the nodes
published. No ROS installation is needed.

    python3 tests/verify.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from harness import ROOT, groups, run_node

ZERO = (0, 0, 0, 0)


def non_zero(grouped):
    return [g for g in grouped if g != ZERO]


CASES = [
    {
        "name": "Teleop 1 - user-defined keys",
        "script": "teleop/teleop_custom_keys.py",
        "keys": ["f\n", "b\n", "r\n", "l\n", "q\n",
                 "f", "b", "r", "l", "q"],
        "settle": 6.0,
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (-5, -5, -5, -5), (5, 5, 5, 5)],
        "describe": ["forward", "backward", "turn right", "turn left"],
    },
    {
        "name": "Teleop 1 - earlier revision",
        "script": "teleop/teleopsahayak.py",
        "keys": ["f\n", "b\n", "r\n", "l\n", "q\n",
                 "f", "b", "r", "l", "q"],
        "settle": 6.0,
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (-2, -2, -2, -2), (2, 2, 2, 2)],
        "describe": ["forward", "backward", "turn right", "turn left"],
    },
    {
        "name": "Teleop 2 - hard-coded W/A/S/D",
        "script": "teleop/teleop_wasd.py",
        "keys": ["w", "s", "a", "d", "x"],
        "settle": 7.0,
        "expect": [(2, -2, 2, -2), (-2, 2, -2, 2), (5, 5, 5, 5), (-5, -5, -5, -5)],
        "describe": ["w", "s", "a", "d"],
    },
]


def run_case(case):
    events, elapsed = run_node(case["script"], case["keys"], settle=case["settle"])
    grouped = groups(events)
    observed = non_zero(grouped)
    expected = case["expect"]

    got = observed[:len(expected)]
    ok = got == expected
    return {
        "case": case,
        "ok": ok,
        "got": got,
        "expected": expected,
        "moves": len(observed),
        "elapsed": elapsed,
        "saw_zero": ZERO in grouped,
    }


def main():
    results = [run_case(case) for case in CASES]

    print("Sahayak teleoperation - published wheel velocities")
    print("node script checked directly, ROS stubbed, no simulation required")
    print()
    print("  %-32s %-14s %-26s %s" % ("node", "key", "published (rb, lb, rf, lf)", "result"))
    print("  " + "-" * 84)

    failures = 0
    for result in results:
        case = result["case"]
        for label, expected in zip(case["describe"], result["expected"]):
            actual = result["got"][case["describe"].index(label)] \
                if case["describe"].index(label) < len(result["got"]) else None
            status = "ok" if actual == expected else "MISMATCH"
            if actual != expected:
                failures += 1
            shown = ", ".join(str(v) for v in actual) if actual else "-"
            print("  %-32s %-14s %-26s %s" % (case["script"], label, "(" + shown + ")", status))
        print()

    for result in results:
        if result["ok"]:
            print("  PASS  %s" % result["case"]["name"])
        else:
            failures += 1
            print("  FAIL  %s" % result["case"]["name"])
            print("        expected %s" % (result["expected"],))
            print("        observed %s" % (result["got"],))

    print()
    print("  %d case(s) checked, %d failure(s)" % (len(results), failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
