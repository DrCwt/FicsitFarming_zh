"""Build zh-Hans locres from the English source locres + a TSV of translations.

Only the string table is rewritten; the entry region (keys/hashes/indexes) is
copied verbatim, so no key or index can drift.
"""
import struct, sys, os

def fs_read(d, p):
    n = struct.unpack_from("<i", d, p)[0]; p += 4
    if n == 0:
        return "", p
    if n > 0:
        return d[p:p + n - 1].decode("utf-8", "replace"), p + n
    n = -n
    return d[p:p + n * 2 - 2].decode("utf-16-le", "replace"), p + n * 2

def fs_write(s):
    if s == "":
        return struct.pack("<i", 0)
    try:
        b = s.encode("ascii") + b"\x00"
        return struct.pack("<i", len(b)) + b
    except UnicodeEncodeError:
        b = s.encode("utf-16-le") + b"\x00\x00"
        return struct.pack("<i", -(len(b) // 2)) + b

def load_tsv(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            idx, _, txt = line.partition("\t")
            out[int(idx)] = txt.replace("\\n", "\n")
    return out

def main(en_path, tsv_path, out_path):
    d = open(en_path, "rb").read()
    str_off = struct.unpack_from("<q", d, 17)[0]
    head = bytearray(d[:str_off])
    p = str_off
    count = struct.unpack_from("<i", d, p)[0]; p += 4
    strings, flags = [], []
    for _ in range(count):
        s, p = fs_read(d, p)
        fl = struct.unpack_from("<I", d, p)[0]; p += 4
        strings.append(s); flags.append(fl)
    assert p == len(d), "locres string table not fully consumed"
    zh = load_tsv(tsv_path)
    missing = [i for i in range(count) if i not in zh]
    if missing:
        raise SystemExit("missing translations for indices: %s" % missing)
    body = bytearray()
    body += struct.pack("<i", count)
    for i, s in enumerate(strings):
        body += fs_write(zh[i])
        body += struct.pack("<I", flags[i])
    data = bytes(head) + bytes(body)
    assert struct.unpack_from("<q", data, 17)[0] == str_off
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    open(out_path, "wb").write(data)
    print("wrote %s  (%d strings, %d -> %d bytes)" % (out_path, count, len(d), len(data)))

if __name__ == "__main__":
    main(*sys.argv[1:4])
