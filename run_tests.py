"""Automated test runner for HELearn 30-day curriculum.

Usage:
    python run_tests.py 1              # Run Day 1 tests against exercise.py
    python run_tests.py 1 --solution   # Run Day 1 tests against solution.py
    python run_tests.py 1-6 --solution # Run Days 1..6 against solution.py
    python run_tests.py all --solution # Run all 30 days against solution.py
"""

from __future__ import annotations

import argparse
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def find_day_dir(day_num: int) -> Path:
    prefix = f"day{day_num:02d}_"
    days_root = ROOT / "days"
    for entry in sorted(days_root.iterdir()):
        if entry.is_dir() and entry.name.startswith(prefix):
            return entry
    raise FileNotFoundError(f"No directory found for day {day_num:02d} under {days_root}")


def run_day(day_num: int, use_solution: bool) -> bool:
    day_dir = find_day_dir(day_num)
    env_flag = "1" if use_solution else "0"
    os.environ["HELEARN_USE_SOLUTION"] = env_flag

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    if str(day_dir) not in sys.path:
        sys.path.insert(0, str(day_dir))

    # Clear cached exercise/solution/test_exercise modules when running multiple days
    for mod_name in ("exercise", "solution", "test_exercise"):
        sys.modules.pop(mod_name, None)

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(day_dir), pattern="test_exercise.py", top_level_dir=str(day_dir))
    mode = "SOLUTION" if use_solution else "EXERCISE"
    print(f"\n=== Day {day_num:02d} ({day_dir.name}) [{mode}] ===")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def parse_target(target: str) -> list[int]:
    if target.lower() == "all":
        return list(range(1, 31))
    if "-" in target:
        a, b = target.split("-", 1)
        return list(range(int(a), int(b) + 1))
    return [int(target)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run HELearn daily tests.")
    parser.add_argument("target", help="Day number (e.g. 1), range (1-6), or 'all'")
    parser.add_argument("--solution", action="store_true", help="Test reference solution.py instead of exercise.py")
    args = parser.parse_args()

    days = parse_target(args.target)
    passed = 0
    failed = []
    for d in days:
        ok = run_day(d, args.solution)
        if ok:
            passed += 1
        else:
            failed.append(d)

    print(f"\nSummary: {passed}/{len(days)} days passed.")
    if failed:
        print(f"Failed days: {failed}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
