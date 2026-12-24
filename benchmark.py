"""Audit the public two-seed LIBERO evaluation, using the Python standard library."""
import csv
from collections import Counter
from pathlib import Path
from statistics import median

DATA = Path(__file__).parent / "data" / "libero.csv"
BUDGET = {"spatial": 220, "object": 280, "goal": 300, "10": 520}
SEEDS = (0, 20)
FIELDS = ["suite", "task", "seed", "success", "turns", "steps", "median_reply_ms"]


def read_runs(path=DATA):
    runs = {}
    with open(path, encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected LIBERO results schema")
        for row in reader:
            suite = row["suite"]
            task, seed, success, turns, steps, ms = (int(row[k]) for k in FIELDS[1:])
            key = suite, task, seed
            if suite not in BUDGET or task not in range(10) or seed not in SEEDS:
                raise ValueError(f"Unknown evaluation case {key}")
            if key in runs:
                raise ValueError(f"Duplicate evaluation case {key}")
            if success not in (0, 1) or min(turns, steps, ms) <= 0 or steps > BUDGET[suite]:
                raise ValueError(f"Invalid outcome for {key}")
            runs[key] = (success, turns, steps, ms)
    expected = len(BUDGET) * 10 * len(SEEDS)
    if len(runs) != expected:
        raise ValueError(f"Incomplete grid of tasks and seeds ({len(runs)}/{expected})")
    return runs


def transitions(runs):
    return Counter(tuple(runs[s, t, k][0] for k in SEEDS)
                   for s in BUDGET for t in range(10))


def report(runs):
    print("Suite         seed 0   seed 20   pooled")
    for suite in BUDGET:
        a, b = [sum(runs[suite, task, seed][0] for task in range(10)) for seed in SEEDS]
        print(f"libero_{suite:<7} {a:2}/10     {b:2}/10    {a+b:2}/20")
    wins = sum(v[0] for v in runs.values())
    print(f"\nCompleted episodes: {wins}/{len(runs)} successful ({wins/len(runs):.2%})")
    for seed in SEEDS:
        samples = [v for k, v in runs.items() if k[-1] == seed]
        p50 = median(v[3] for v in samples)
        print(f"Seed {seed:2} | {sum(v[0] for v in samples)}/40 | "
              f"median of per-episode median reply times {p50 / 1000:.2f} s")
    counts = transitions(runs)
    print(f"Both succeeded: {counts[1, 1]} | Both failed: {counts[0, 0]} | "
          f"Changed: {counts[1, 0] + counts[0, 1]}")


if __name__ == "__main__":
    report(read_runs())
