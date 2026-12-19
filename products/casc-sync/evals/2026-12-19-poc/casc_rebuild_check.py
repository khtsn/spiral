"""Proof of concept: rebuild the master's data.NNN archives from another
install's local blobs, in memory, and check the result is byte-identical.

Usage: python3 -I casc_rebuild_check.py <master SC2Data> <local SC2Data> [archive numbers...]

For every master archive it walks the master index in offset order and builds
the same byte stream from:
  - the local install's copy of each blob (found by key, wherever it sits),
    with its 30-byte local header taken from the master's manifest;
  - bytes fetched from the master only for blobs the local install lacks and
    for any bytes of the archive that no index entry covers.
It then compares SHA-256 of the rebuilt stream with the real master file.
Nothing is written anywhere; this only reads.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casc_compare import HEADER_LEN, archive_sizes, load_idx  # noqa: E402


def main(argv):
    mroot, lroot = argv[1], argv[2]
    mdata, ldata = os.path.join(mroot, "data"), os.path.join(lroot, "data")
    master, _ = load_idx(mdata)
    local, _ = load_idx(ldata)
    msizes = archive_sizes(mdata)
    lsizes = archive_sizes(ldata)
    wanted = [int(a) for a in argv[3:]] or sorted(msizes)

    by_archive = {}
    for key, (a, o, s) in master.items():
        if s:
            by_archive.setdefault(a, []).append((o, s, key))

    lfiles = {a: open(os.path.join(ldata, "data.%03d" % a), "rb") for a in lsizes}
    tot_local = tot_fetch_blob = tot_fetch_gap = tot_manifest = 0
    ok = 0
    for a in wanted:
        entries = sorted(by_archive.get(a, []))
        h_new = hashlib.sha256()
        h_ref = hashlib.sha256()
        from_local = fetch_blob = fetch_gap = 0
        with open(os.path.join(mdata, "data.%03d" % a), "rb") as mf:
            pos = 0
            for o, s, key in entries:
                if o < pos:
                    # overlapping/stale index entry: already covered
                    continue
                if o > pos:  # bytes no index entry covers
                    mf.seek(pos)
                    gap = mf.read(o - pos)
                    h_new.update(gap)
                    h_ref.update(gap)
                    fetch_gap += len(gap)
                mf.seek(o)
                ref = mf.read(s)
                h_ref.update(ref)
                loc = local.get(key)
                usable = (
                    loc is not None
                    and loc[2] == s
                    and loc[0] in lsizes
                    and loc[1] + s <= lsizes[loc[0]]
                    and s >= HEADER_LEN
                )
                if usable:
                    lf = lfiles[loc[0]]
                    lf.seek(loc[1])
                    blob = bytearray(lf.read(s))
                    # the 30-byte local header is not portable (bytes 26-29 depend on
                    # the location, and some writers zero the key tail), so the
                    # manifest carries the master's header for every blob
                    blob[:HEADER_LEN] = ref[:HEADER_LEN]
                    h_new.update(blob)
                    from_local += s
                    tot_manifest += HEADER_LEN
                else:
                    h_new.update(ref)  # would be fetched from the master
                    fetch_blob += s
                pos = o + s
            if pos < msizes[a]:
                mf.seek(pos)
                tail = mf.read()
                h_new.update(tail)
                h_ref.update(tail)
                fetch_gap += len(tail)
        same = h_new.digest() == h_ref.digest()
        ok += same
        tot_local += from_local
        tot_fetch_blob += fetch_blob
        tot_fetch_gap += fetch_gap
        print(
            "data.%03d %s  local=%8.1f MB  fetch(missing blobs)=%7.2f MB  fetch(unindexed)=%7.2f MB"
            % (a, "IDENTICAL" if same else "DIFFERENT", from_local / 2**20,
               fetch_blob / 2**20, fetch_gap / 2**20),
            flush=True,
        )
    total = tot_local + tot_fetch_blob + tot_fetch_gap
    print(
        "\n%d/%d archives rebuilt byte-identical. Of %.2f GB: %.2f GB reused from the local "
        "install (%.2f%%), %.1f MB fetched for missing blobs, %.1f MB for unindexed bytes, "
        "%.1f KB of blob headers in the manifest."
        % (ok, len(wanted), total / 2**30, tot_local / 2**30, 100 * tot_local / total,
           tot_fetch_blob / 2**20, tot_fetch_gap / 2**20, tot_manifest / 1024)
    )


if __name__ == "__main__":
    main(sys.argv)
