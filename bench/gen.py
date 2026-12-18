"""Writes the synthetic workspace for bench.sh.

Usage: gen.py MODE DIR
  spawns  50 packages of 10 genrules, each writing 40 outputs of 16 KiB of
          random bytes with one process per output: 20,000 CAS entries
          (320 MiB) and 500 action results.
  split   10 packages of 10 genrules, each splitting 1.6 MiB of random bytes
          into 400 outputs of 4 KiB with one process: 40,000 CAS entries
          (160 MiB) and 100 action results.
"""

import os
import sys


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def genrule(mode, g):
    if mode == "spawns":
        return (
            f'genrule(name = "g{g}", outs = ["g{g}_%d.bin" % o for o in range(40)], '
            'cmd = "for o in $(OUTS); do head -c 16384 /dev/urandom > $$o; done")\n'
        )
    return (
        f'genrule(name = "g{g}", outs = ["g{g}_" + ("00%d" % o)[-3:] for o in range(400)], '
        f'cmd = "head -c {400 * 4096} /dev/urandom | split -b 4096 -d -a 3 - $(@D)/g{g}_")\n'
    )


def main(mode, root):
    packages = {"spawns": 50, "split": 10}.get(mode)
    if packages is None:
        sys.exit(f"unknown mode {mode}")
    write(os.path.join(root, "MODULE.bazel"), "")
    write(os.path.join(root, "BUILD.bazel"), "")
    for p in range(packages):
        write(
            os.path.join(root, f"p{p}", "BUILD.bazel"),
            "".join(genrule(mode, g) for g in range(10)),
        )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
