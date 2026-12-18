"""Summarizes a results.tsv written by bench.sh as Markdown.

Usage: summarize.py RESULTS_TSV

The median build wall time of each binary and the median of the per-round
differences (patched - base, the two builds of one round on one runner).
Round 0 is left out.
"""

import csv
import statistics
import sys
from collections import defaultdict


def main(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["round"] != "0"]
    failed = [r for r in rows if r["rc"] != "0"]
    rounds = defaultdict(dict)
    for r in rows:
        if r["rc"] == "0":
            rounds[r["round"]][r["arm"]] = float(r["wall_ms"])
    pairs = [p for p in rounds.values() if len(p) == 2]
    base = [p["base"] for p in pairs]
    new = [p["patched"] for p in pairs]
    diffs = [p["patched"] - p["base"] for p in pairs]
    print("| metric | pairs | base median | patched median | median of patched - base | patched faster in |")
    print("|---|---|---|---|---|---|")
    print(
        f"| cold disk cache build wall time (ms) | {len(pairs)} | {statistics.median(base):.0f} "
        f"| {statistics.median(new):.0f} | {statistics.median(diffs):+.0f} "
        f"| {sum(d < 0 for d in diffs)}/{len(pairs)} rounds |"
    )
    if failed:
        print()
        print("Failed builds (left out): " + ", ".join(f"{r['round']}/{r['arm']} rc={r['rc']}" for r in failed))


if __name__ == "__main__":
    main(sys.argv[1])
