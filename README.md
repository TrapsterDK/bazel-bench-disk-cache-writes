# bazel-bench-disk-cache-writes

Benchmarks a change to Bazel on GitHub-hosted runners against the
bazelbuild/bazel master commit it is based on:

- `patched`: `DiskCacheClient` holds one of 2 permits per core around the
  write, fsync and rename of every disk cache entry, instead of running all of
  them at once.

Both binaries are built from [TrapsterDK/bazel](https://github.com/TrapsterDK/bazel)
at the SHAs in `.github/workflows/bench.yml`.

## Workloads (`bench/gen.py`)

Both run with `--spawn_strategy=local` and an empty `--disk_cache`. Metrics:
the wall time of `bazel build //...`, which waits for the disk cache uploads,
and how long other I/O on the disk waits during the build: `bench/probe.py`
writes, fsyncs and renames a 4 KiB file next to the disk cache every 100 ms,
and the 99th percentile and maximum of those latencies are reported.

- `spawns`: 500 genrules, each writing 40 outputs of 16 KiB of random bytes
  with one `head` process per output: 20,000 CAS entries and 500 action
  results.
- `split`: 100 genrules, each splitting 1.6 MiB of random bytes into 400
  outputs of 4 KiB with one `split` process: 40,000 CAS entries and 100
  action results.

## Method (`bench/bench.sh`)

In each round both binaries build once, one after the other on the same
runner, each with a fresh server, a deleted output base and an empty disk
cache; the binary that goes first alternates between rounds. Round 0 fills the
repository cache and isn't reported. `bench/summarize.py` prints the median of
each binary and the median of the per-round differences. The raw results, logs,
profiles and probe latencies are uploaded as the `res-<workload>` artifacts.
