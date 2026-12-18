"""Summarizes a results.tsv written by bench.sh as Markdown.

Usage: summarize.py RESULTS_TSV...

For each workload: the median build wall time of each binary and the median of the per-round
differences (patched - base, the two builds of one round on one runner).
Round 0 is left out.
"""

import csv
import statistics
import sys
from collections import defaultdict


def main(paths):
    rows = []
    for path in paths:
        with open(path, newline="", encoding="utf-8") as f:
            rows += [r for r in csv.DictReader(f, delimiter="\t") if r["round"] != "0"]
    failed = [r for r in rows if r["rc"] != "0"]
    rounds = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r["rc"] == "0":
            rounds[r["mode"]][r["round"]][r["arm"]] = float(r["wall_ms"])
    print("| workload | pairs | base median (ms) | patched median (ms) | median of patched - base (ms) | patched faster in |")
    print("|---|---|---|---|---|---|")
    for mode, by_round in sorted(rounds.items()):
        pairs = [p for p in by_round.values() if len(p) == 2]
        base = [p["base"] for p in pairs]
        new = [p["patched"] for p in pairs]
        diffs = [p["patched"] - p["base"] for p in pairs]
        print(
            f"| {mode} | {len(pairs)} | {statistics.median(base):.0f} "
            f"| {statistics.median(new):.0f} | {statistics.median(diffs):+.0f} "
            f"| {sum(d < 0 for d in diffs)}/{len(pairs)} rounds |"
        )
    if failed:
        print()
        print("Failed builds (left out): " + ", ".join(f"{r['mode']}/{r['round']}/{r['arm']} rc={r['rc']}" for r in failed))


if __name__ == "__main__":
    main(sys.argv[1:])
