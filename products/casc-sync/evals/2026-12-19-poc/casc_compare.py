"""Read-only comparison of CASC local storage across installs.

Usage: python3 -I casc_compare.py <SC2Data dir> <SC2Data dir> [...]
First dir is treated as the master. Nothing is written into the game folders.
"""
import os
import struct
import sys
from collections import Counter

HEADER_LEN = 30  # per-blob local header inside data.NNN


def load_idx(data_dir):
    """Return {ekey9: (archive, offset, size)} from the newest idx per bucket."""
    newest = {}
    for name in os.listdir(data_dir):
        if not name.lower().endswith(".idx") or len(name) != 14:
            continue
        bucket, ver = name[:2].lower(), int(name[2:10], 16)
        if bucket not in newest or ver > newest[bucket][0]:
            newest[bucket] = (ver, name)
    entries = {}
    info = []
    for bucket in sorted(newest):
        path = os.path.join(data_dir, newest[bucket][1])
        with open(path, "rb") as f:
            buf = f.read()
        hdr_size, _hdr_hash = struct.unpack_from("<II", buf, 0)
        ver, bkt, extra, size_len, offs_len, key_len, offs_bits = struct.unpack_from(
            "<HBBBBBB", buf, 8
        )
        pos = (8 + hdr_size + 0x0F) & ~0x0F
        ent_size, _ent_hash = struct.unpack_from("<II", buf, pos)
        pos += 8
        rec = key_len + offs_len + size_len
        info.append((ver, bkt, key_len, offs_len, size_len, offs_bits, ent_size // rec))
        for i in range(ent_size // rec):
            p = pos + i * rec
            key = buf[p : p + key_len]
            packed = int.from_bytes(buf[p + key_len : p + key_len + offs_len], "big")
            size = int.from_bytes(buf[p + key_len + offs_len : p + rec], "little")
            archive = packed >> offs_bits
            offset = packed & ((1 << offs_bits) - 1)
            entries[key] = (archive, offset, size)
    return entries, info


def archive_sizes(data_dir):
    out = {}
    for name in os.listdir(data_dir):
        if name.startswith("data.") and name[5:].isdigit():
            out[int(name[5:])] = os.path.getsize(os.path.join(data_dir, name))
    return out


def read_blob(data_dir, loc):
    archive, offset, size = loc
    with open(os.path.join(data_dir, "data.%03d" % archive), "rb") as f:
        f.seek(offset)
        return f.read(size)


def sanity(name, data_dir, entries):
    sizes = archive_sizes(data_dir)
    bad = sum(
        1 for a, o, s in entries.values() if a not in sizes or o + s > sizes[a]
    )
    # header check on a sample: first 16 bytes = reversed EKey, next 4 = size
    sample = list(entries.items())[:: max(1, len(entries) // 400)]
    ok = 0
    for key, loc in sample:
        if loc[0] not in sizes:
            continue
        h = read_blob(data_dir, (loc[0], loc[1], HEADER_LEN))
        if h[:16][::-1][:9] == key and struct.unpack_from("<I", h, 16)[0] == loc[2]:
            ok += 1
    total = sum(s for _, _, s in entries.values())
    disk = sum(sizes.values())
    print(
        "%-8s entries=%d indexed=%.2f GB archives=%d on-disk=%.2f GB "
        "out-of-range=%d header-check=%d/%d"
        % (name, len(entries), total / 2**30, len(sizes), disk / 2**30, bad, ok, len(sample))
    )


def compare(mname, mdir, master, oname, odir, other, sample_n=600):
    common = master.keys() & other.keys()
    m_bytes = sum(s for _, _, s in master.values())
    common_bytes = sum(master[k][2] for k in common)
    same_size = sum(1 for k in common if master[k][2] == other[k][2])
    same_loc = [k for k in common if master[k] == other[k]]
    same_loc_bytes = sum(master[k][2] for k in same_loc)
    missing = master.keys() - other.keys()
    missing_bytes = sum(master[k][2] for k in missing)
    extra = other.keys() - master.keys()
    extra_bytes = sum(other[k][2] for k in extra)
    print("\n== %s (master) vs %s" % (mname, oname))
    print(
        "  blobs of master present in %s: %d/%d (%.2f%%), bytes %.2f/%.2f GB (%.2f%%)"
        % (oname, len(common), len(master), 100 * len(common) / len(master),
           common_bytes / 2**30, m_bytes / 2**30, 100 * common_bytes / m_bytes)
    )
    print("  ... with identical size: %d" % same_size)
    print(
        "  ... at the same archive+offset: %d blobs, %.3f GB (%.2f%% of master bytes)"
        % (len(same_loc), same_loc_bytes / 2**30, 100 * same_loc_bytes / m_bytes)
    )
    print(
        "  missing in %s (real delta to transfer): %d blobs, %.1f MB"
        % (oname, len(missing), missing_bytes / 2**20)
    )
    have_o = archive_sizes(odir)
    on_disk = sum(master[k][2] for k in common if other[k][0] in have_o and other[k][1] + other[k][2] <= have_o[other[k][0]])
    print("  shared blobs actually on disk in %s: %.2f GB" % (oname, on_disk / 2**30))
    print("  only in %s (not in master): %d blobs, %.1f MB" % (oname, len(extra), extra_bytes / 2**20))

    # byte-level check on a sample of shared blobs
    keys = sorted(common)
    keys = keys[:: max(1, len(keys) // sample_n)]
    full = body = hdr22 = 0
    diff_pos = Counter()
    n = 0
    have = archive_sizes(odir)
    for k in keys:
        if master[k][2] != other[k][2] or other[k][0] not in have:
            continue
        a = read_blob(mdir, master[k])
        b = read_blob(odir, other[k])
        if len(a) != len(b) or len(a) < HEADER_LEN:
            continue
        n += 1
        if a == b:
            full += 1
        if a[HEADER_LEN:] == b[HEADER_LEN:]:
            body += 1
        if a[:22] == b[:22]:
            hdr22 += 1
        for i in range(HEADER_LEN):
            if a[i] != b[i]:
                diff_pos[i] += 1
    print(
        "  byte check on %d shared blobs: whole blob identical=%d, payload (after 30-byte "
        "header) identical=%d, header bytes 0-21 identical=%d" % (n, full, body, hdr22)
    )
    print("  header byte positions that differ: %s" % dict(sorted(diff_pos.items())))


def size_hist(name, entries):
    edges = [4 << 10, 16 << 10, 64 << 10, 256 << 10, 1 << 20, 4 << 20, 1 << 62]
    labels = ["<4K", "4-16K", "16-64K", "64-256K", "256K-1M", "1-4M", ">4M"]
    cnt = [0] * len(edges)
    byt = [0] * len(edges)
    for _, _, s in entries.values():
        for i, e in enumerate(edges):
            if s < e:
                cnt[i] += 1
                byt[i] += s
                break
    total = sum(byt)
    print("\nblob size distribution in %s:" % name)
    for l, c, b in zip(labels, cnt, byt):
        print("  %-8s blobs=%7d bytes=%8.2f GB (%5.1f%%)" % (l, c, b / 2**30, 100 * b / total))


def main(argv):
    dirs = argv[1:]
    names = ["master"] + ["other%d" % i for i in range(1, len(dirs))]
    loaded = []
    for name, d in zip(names, dirs):
        data_dir = os.path.join(d, "data")
        entries, info = load_idx(data_dir)
        print("%s = %s" % (name, d))
        print("  idx fields (ver,bucket,key,offs,size,offsBits,count) first: %s" % (info[0],))
        sanity(name, data_dir, entries)
        loaded.append((name, data_dir, entries))
    for name, data_dir, entries in loaded[1:]:
        compare(loaded[0][0], loaded[0][1], loaded[0][2], name, data_dir, entries)
    size_hist(loaded[0][0], loaded[0][2])


if __name__ == "__main__":
    main(sys.argv)
