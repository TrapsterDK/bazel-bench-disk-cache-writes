#!/usr/bin/env bash
# Benchmarks base/bazel against patched/bazel on one runner (see README.md).
#
# Usage: bench.sh MODE BINDIR WORKSPACE OUTDIR ROUNDS
#   MODE     the workload gen.py wrote (spawns or split)
#   BINDIR   contains base/bazel and patched/bazel
#   ROUNDS   measured rounds; in each, both binaries build the workspace with a
#            fresh server, a clean output base and an empty disk cache, and the
#            binary that goes first alternates between rounds
set -u

MODE=$1 BINDIR=$2 WS=$3 OUT=$4 ROUNDS=$5
ROOT=${BENCH_ROOT:-$HOME/b}
mkdir -p "$OUT/logs" "$OUT/profiles" "$ROOT"
RES=$OUT/results.tsv
printf 'mode\tround\tarm\trc\twall_ms\n' > "$RES"

# bz ARM COMMAND...: every binary has its own output base and disk cache.
bz() {
  local arm=$1; shift
  (cd "$WS" && "$BINDIR/$arm/bazel" --nohome_rc --nosystem_rc \
    --output_user_root="$ROOT/u-$arm" --output_base="$ROOT/ob-$arm" "$@")
}

round() {
  local r=$1 arm=$2
  local id="${r}_${arm}" t0 t1 rc
  bz "$arm" shutdown > /dev/null 2>&1
  rm -rf "$ROOT/ob-$arm" "$ROOT/dc-$arm"
  sync
  t0=$(date +%s%N)
  bz "$arm" build --color=no --curses=no --noshow_progress --lockfile_mode=off \
    --experimental_convenience_symlinks=ignore --repository_cache="$ROOT/repo" \
    --spawn_strategy=local --disk_cache="$ROOT/dc-$arm" \
    --profile="$OUT/profiles/$id.json.gz" //... > "$OUT/logs/$id.log" 2>&1
  rc=$?
  t1=$(date +%s%N)
  printf '%s\t%s\t%s\t%s\t%s\n' "$MODE" "$r" "$arm" "$rc" "$(( (t1 - t0) / 1000000 ))" >> "$RES"
  bz "$arm" shutdown > /dev/null 2>&1
}

# Round 0 fills the repository cache and the page cache and isn't reported.
for r in $(seq 0 "$ROUNDS"); do
  if (( r % 2 == 0 )); then order=(base patched); else order=(patched base); fi
  for arm in "${order[@]}"; do
    echo "round $r: $arm"
    round "$r" "$arm"
  done
done
cat "$RES"
