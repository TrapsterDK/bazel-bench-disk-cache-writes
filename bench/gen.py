"""Writes the synthetic workspace for bench.sh.

Usage: gen.py DIR

50 packages of 10 genrules, each writing 40 outputs of 16 KiB of random bytes:
a build with an empty disk cache stores 20,000 CAS entries (320 MiB) and 500
action results.
"""

import os
import sys

PACKAGES, GENRULES, OUTPUTS, SIZE = 50, 10, 40, 16384


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main(root):
    write(os.path.join(root, "MODULE.bazel"), "")
    write(os.path.join(root, "BUILD.bazel"), "")
    for p in range(PACKAGES):
        rules = "".join(
            f'genrule(name = "g{g}", outs = ["g{g}_%d.bin" % o for o in range({OUTPUTS})], '
            f'cmd = "for o in $(OUTS); do head -c {SIZE} /dev/urandom > $$o; done")\n'
            for g in range(GENRULES)
        )
        write(os.path.join(root, f"p{p}", "BUILD.bazel"), rules)


if __name__ == "__main__":
    main(sys.argv[1])
