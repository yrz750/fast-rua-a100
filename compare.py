"""Compare two decisions made from a shared simulator state."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

DEMO = Path(__file__).parent / "examples" / "synthetic.csv"
ARMS = ("continue", "intervene")


def audit(rows):
    """Pair by case, then require a matching, nonempty pre-decision state ID."""
    pairs = defaultdict(dict)
    for row in rows:
        case, arm, state, outcome = (row[k].strip() for k in ("case", "arm", "start", "success"))
        if not case or not state or arm not in ARMS or outcome not in {"0", "1"}:
            raise ValueError("Expected case, valid arm, start ID, and binary success")
        if arm in pairs[case]:
            raise ValueError(f"Repeated arm for {case}")
        pairs[case][arm] = (state, int(outcome))

    counts = Counter()
    for arms in pairs.values():
        if len(arms) != 2:
            counts["missing"] += 1
            continue
        (a, x), (b, y) = (arms[k] for k in ARMS)
        if a != b:
            counts["mismatched"] += 1
            continue
        counts[x, y] += 1
    return counts


def summarize(counts):
    both, lost, gained, neither = (counts[k] for k in ((1, 1), (1, 0), (0, 1), (0, 0)))
    n = both + lost + gained + neither
    if not n:
        raise ValueError("No matched pairs")
    return {
        "matched": n,
        "missing_arm": counts["missing"],
        "different_start": counts["mismatched"],
        "both_succeed": both,
        "both_fail": neither,
        "gains": gained,
        "losses": lost,
        "continue_rate": (both + lost) / n,
        "intervene_rate": (both + gained) / n,
        "delta_pp": 100 * (gained - lost) / n,
        "changed_fraction": (gained + lost) / n,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=DEMO)
    args = parser.parse_args()
    if args.file.resolve() == DEMO.resolve():
        print("SYNTHETIC EXAMPLE | No benchmark measurements")
    with args.file.open(encoding="utf-8-sig", newline="") as f:
        report = summarize(audit(csv.DictReader(f)))
    for name, value in report.items():
        if name.endswith(("_rate", "_fraction")):
            value = f"{value:.1%}"
        if name == "delta_pp":
            value = f"{value:+.2f} percentage points"
        print(f"{name:20} {value}")


if __name__ == "__main__":
    main()
