"""Measures how long other I/O on the disk waits while a build runs.

Usage: probe.py DIR OUT

Every 100 ms, writes 4 KiB to a new file in DIR, fsyncs it and renames it over
the previous one, which is what a disk cache write does, and appends the
milliseconds that took to OUT. Runs until killed.
"""

import os
import sys
import time


def main(root, out):
    data = os.urandom(4096)
    tmp, dst = os.path.join(root, "probe.tmp"), os.path.join(root, "probe")
    with open(out, "w", encoding="utf-8") as log:
        while True:
            t0 = time.monotonic()
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
            os.write(fd, data)
            os.fsync(fd)
            os.close(fd)
            os.rename(tmp, dst)
            log.write(f"{(time.monotonic() - t0) * 1000:.3f}\n")
            log.flush()
            time.sleep(0.1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
