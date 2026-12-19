"""Measure what an aligned fixed-block syncer (Syncthing-style) could reuse.

Usage: python3 -I fixed_block_overlap.py <master SC2Data> <other SC2Data>
Hashes every data.NNN in 128 KiB aligned blocks, derives 512 KiB / 1 MiB / 2 MiB
block identities from those, and reports how many master blocks exist anywhere
(any file, any aligned position) in the other install. Read-only.
"""
import hashlib
import os
import sys
from concurrent.futures import ThreadPoolExecutor

BASE = 128 * 1024
FACTORS = {"128 KiB": 1, "512 KiB": 4, "1 MiB": 8, "2 MiB": 16}


def hash_file(path):
    digests = []
    sizes = []
    with open(path, "rb", buffering=0) as f:
        while True:
            buf = f.read(BASE * 64)
            if not buf:
                break
            for i in range(0, len(buf), BASE):
                part = buf[i : i + BASE]
                digests.append(hashlib.sha256(part).digest())
                sizes.append(len(part))
    return digests, sizes


def scan(root):
    data = os.path.join(root, "data")
    names = sorted(n for n in os.listdir(data) if n.startswith("data.") and n[5:].isdigit())
    with ThreadPoolExecutor(4) as ex:
        results = list(ex.map(lambda n: hash_file(os.path.join(data, n)), names))
    return results


def blocks(results, factor):
    """Yield (identity, size) for aligned blocks of BASE*factor."""
    for digests, sizes in results:
        for i in range(0, len(digests), factor):
            ident = b"".join(digests[i : i + factor])
            yield hashlib.sha256(ident).digest(), sum(sizes[i : i + factor])


def main(argv):
    master = scan(argv[1])
    other = scan(argv[2])
    for label, factor in FACTORS.items():
        have = {h for h, _ in blocks(other, factor)}
        total = reuse = n = n_reuse = 0
        for h, size in blocks(master, factor):
            total += size
            n += 1
            if h in have:
                reuse += size
                n_reuse += 1
        print(
            "block %-8s master blocks=%6d reusable from other=%6d  bytes %.2f / %.2f GB (%.2f%%)"
            % (label, n, n_reuse, reuse / 2**30, total / 2**30, 100 * reuse / total)
        )


if __name__ == "__main__":
    main(sys.argv)
