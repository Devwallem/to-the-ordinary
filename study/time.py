"""Reconstruct subgroup time means from the 2024 NBS time-use bulletins.
Run with Python 3.9+ and no third-party libraries. See README.md for scope.
"""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

def fmt(x, digits=3):
    return str(x.quantize(D(10) ** -digits, rounding=ROUND_HALF_UP))

def mean_band(minutes, pct):
    # Low, central, high under rounding to minutes and 0.1 percentage points.
    return tuple((minutes + k * D("0.5")) * (pct + k * D("0.05")) / 100
                 for k in (-1, 0, 1))

def load():
    means = {}
    with Path(__file__).with_name("time.csv").open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            a, g = row["activity"], row["group"]
            means[a, g] = m = mean_band(D(row["minutes_if_active"]), D(row["percent_active"]))
            if g == "all":
                # The 3 published whole-population means should be compatible.
                official = D(row["official_overall_minutes"])
                assert m[0] <= official + D("0.5") and m[2] >= official - D("0.5")
    for g in ("all", "F", "M"):
        means["sum", g] = tuple(x + y for x, y in zip(means["paid", g], means["unpaid", g]))
    return means

if __name__ == "__main__":
    ms = load()
    print("minutes/day       all         M         F       F-M     F-M rounding range")
    for a in ("paid", "unpaid", "sum", "discretionary"):
        male = ms[a, "M"]
        female = ms[a, "F"]
        low, mid, high = [x - y for x, y in zip(female, reversed(male))]
        print(f"{a:14s} {fmt(ms[a, 'all'][1]):>7s}   {fmt(male[1]):>7s}   {fmt(female[1]):>7s}   {fmt(mid):>7s}    [{fmt(low,4)}, {fmt(high,4)}]")
