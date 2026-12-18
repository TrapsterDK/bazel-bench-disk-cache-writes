"""Summarizes a results.tsv written by bench.sh as Markdown.

Usage: summarize.py RESULTS_TSV...

For each workload and metric: the median of each binary and the median of the per-round
differences (patched - base, the two builds of one round on one runner). The metrics are the
build wall time and the 99th percentile and maximum latency of the probe.py writes during the
build.
Round 0 is left out.
"""

import csv
import statistics
import sys
from collections import defaultdict

METRICS = [
    ("wall_ms", "build wall time"),
    ("probe_p99_ms", "probe write p99"),
    ("probe_max_ms", "probe write max"),
]


def main(paths):
    rows = []
    for path in paths:
        with open(path, newline="", encoding="utf-8") as f:
            rows += [r for r in csv.DictReader(f, delimiter="\t") if r["round"] != "0"]
    failed = [r for r in rows if r["rc"] != "0"]
    rounds = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r["rc"] == "0":
            rounds[r["mode"]][r["round"]][r["arm"]] = r
    print("| workload | metric (ms) | pairs | base median | patched median | median of patched - base | patched lower in |")
    print("|---|---|---|---|---|---|---|")
    for mode, by_round in sorted(rounds.items()):
        pairs = [p for p in by_round.values() if len(p) == 2]
        for metric, name in METRICS:
            base = [float(p["base"][metric]) for p in pairs]
            new = [float(p["patched"][metric]) for p in pairs]
            diffs = [n - b for b, n in zip(base, new)]
            print(
                f"| {mode} | {name} | {len(pairs)} | {statistics.median(base):.1f} "
                f"| {statistics.median(new):.1f} | {statistics.median(diffs):+.1f} "
                f"| {sum(d < 0 for d in diffs)}/{len(pairs)} rounds |"
            )
    if failed:
        print()
        print("Failed builds (left out): " + ", ".join(f"{r['mode']}/{r['round']}/{r['arm']} rc={r['rc']}" for r in failed))


if __name__ == "__main__":
    main(sys.argv[1:])
