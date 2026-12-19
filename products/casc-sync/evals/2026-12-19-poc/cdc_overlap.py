"""Measure content-defined-chunk overlap between two CASC installs with desync.

Usage: python3 -I cdc_overlap.py <desync.exe> <work dir> <master SC2Data> <other SC2Data> [min:avg:max KB]
Builds index-only .caibx files (no chunk store) in <work dir>, then reports how
many master bytes are covered by chunks that also exist in the other install.
Read-only for the game folders.
"""
import json
import os
import subprocess
import sys


def index(desync, work, tag, root, sizes):
    data = os.path.join(root, "data")
    chunks = []
    for name in sorted(os.listdir(data)):
        if not (name.startswith("data.") and name[5:].isdigit()):
            continue
        idx = os.path.join(work, "%s-%s-%s.caibx" % (tag, sizes.replace(":", "_"), name))
        if not os.path.exists(idx):
            subprocess.run(
                [desync, "make", "-m", sizes, idx, os.path.join(data, name)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        out = subprocess.run(
            [desync, "inspect-chunks", idx], check=True, capture_output=True, text=True
        ).stdout
        for c in json.loads(out):
            chunks.append((c["id"], c["uncompressed_size"]))
    return chunks


def main(argv):
    desync, work, master_root, other_root = argv[1:5]
    sizes = argv[5] if len(argv) > 5 else "16:64:256"
    os.makedirs(work, exist_ok=True)
    master = index(desync, work, "master", master_root, sizes)
    other = index(desync, work, "other", other_root, sizes)
    have = {cid for cid, _ in other}
    total = sum(s for _, s in master)
    reuse = sum(s for cid, s in master if cid in have)
    print(
        "CDC %s KB: master chunks=%d, bytes reusable from other=%.2f / %.2f GB (%.2f%%), "
        "to transfer=%.2f GB"
        % (sizes, len(master), reuse / 2**30, total / 2**30, 100 * reuse / total,
           (total - reuse) / 2**30)
    )


if __name__ == "__main__":
    main(sys.argv)
