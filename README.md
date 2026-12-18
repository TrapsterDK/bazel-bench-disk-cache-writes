# bazel-bench-disk-cache-writes

Benchmarks a change to Bazel on GitHub-hosted runners against the
bazelbuild/bazel master commit it is based on:

- `patched`: `DiskCacheClient` holds one of 2 permits per core around the
  write, fsync and rename of every disk cache entry, instead of running all of
  them at once.

Both binaries are built from [TrapsterDK/bazel](https://github.com/TrapsterDK/bazel)
at the SHAs in `.github/workflows/bench.yml`.

## Workload (`bench/gen.py`)

50 packages of 10 genrules, each writing 40 outputs of 16 KiB of random bytes,
run with `--spawn_strategy=local`. A build with an empty `--disk_cache` stores
20,000 CAS entries and 500 action results. Metric: the wall time of
`bazel build //...`, which waits for the disk cache uploads.

## Method (`bench/bench.sh`)

In each round both binaries build once, one after the other on the same
runner, each with a fresh server, a deleted output base and an empty disk
cache; the binary that goes first alternates between rounds. Round 0 fills the
repository cache and isn't reported. `bench/summarize.py` prints the median of
each binary and the median of the per-round differences. The raw results, logs
and profiles are uploaded as the `res` artifact.
