"""Unreal Engine .locres reader/writer (versions 0-3, plus UTF-8 optimised variants).

Layout (Optimized = v1/v2/v3):
  magic  : u8[16]  (0x0E,0x14,0x74,0x75, ... )
  version: u8
  strTableOffset: i64
  entryCount    : i32
  entries[entryCount]:
      namespace : FString
      key       : FString
      hash      : u32      (CRC32 of source string, only used by editor)
      for v0: sourceString FString
      for v>=1: strIndex i32
  [at strTableOffset]
  strCount : i32
  strings[strCount]: FString
"""
import struct, sys, json, os

MAGIC = bytes.fromhex("0E147475" "674A03FC" "4A15909D" "C3377F1B")


class Reader:
    def __init__(self, data):
        self.d = data
        self.p = 0

    def u8(self):
        v = self.d[self.p]; self.p += 1; return v

    def u32(self):
        v = struct.unpack_from("<I", self.d, self.p)[0]; self.p += 4; return v

    def i32(self):
        v = struct.unpack_from("<i", self.d, self.p)[0]; self.p += 4; return v

    def i64(self):
        v = struct.unpack_from("<q", self.d, self.p)[0]; self.p += 8; return v

    def fstring(self):
        n = self.i32()
        if n == 0:
            return ""
        if n > 0:
            raw = self.d[self.p:self.p + n]; self.p += n
            return raw.split(b"\x00", 1)[0].decode("utf-8", "replace")
        n = -n
        raw = self.d[self.p:self.p + n * 2]; self.p += n * 2
        return raw.decode("utf-16-le", "replace").split("\x00", 1)[0]


def _fstring_out(s):
    if s == "":
        return struct.pack("<i", 0)
    try:
        b = s.encode("ascii") + b"\x00"
        return struct.pack("<i", len(b)) + b
    except UnicodeEncodeError:
        b = s.encode("utf-16-le") + b"\x00\x00"
        return struct.pack("<i", -(len(b) // 2)) + b


def read_locres(path):
    data = open(path, "rb").read()
    r = Reader(data)
    magic = data[:16]
    r.p = 16
    version = r.u8()
    str_table_offset = None
    if version >= 1:
        str_table_offset = r.i64()
    count = r.i32()
    entries = []
    for _ in range(count):
        ns = r.fstring()
        key = r.fstring()
        h = r.u32()
        if version == 0:
            val = r.fstring()
            entries.append({"namespace": ns, "key": key, "hash": h, "value": val})
        else:
            idx = r.i32()
            entries.append({"namespace": ns, "key": key, "hash": h, "index": idx})
    if version >= 1:
        r.p = str_table_offset
        str_count = r.i32()
        strs = [r.fstring() for _ in range(str_count)]
        for e in entries:
            i = e.pop("index")
            e["value"] = strs[i] if 0 <= i < len(strs) else ""
    return {"version": version, "magic": magic, "entries": entries}


def write_locres(path, entries, version=3, magic=MAGIC):
    """entries: list of {namespace,key,value} (hash recomputed as crc32 of value? kept 0)"""
    strings = []
    index = {}
    for e in entries:
        v = e.get("value", "")
        if v not in index:
            index[v] = len(strings)
            strings.append(v)
    head = bytearray()
    head += magic
    head += bytes([version])
    head += struct.pack("<q", 0)          # placeholder for str table offset
    head += struct.pack("<i", len(entries))
    for e in entries:
        head += _fstring_out(e["namespace"])
        head += _fstring_out(e["key"])
        head += struct.pack("<I", e.get("hash", 0) & 0xFFFFFFFF)
        head += struct.pack("<i", index[e.get("value", "")])
    str_off = len(head)
    body = bytearray()
    body += struct.pack("<i", len(strings))
    for s in strings:
        body += _fstring_out(s)
    struct.pack_into("<q", head, 17, str_off)
    open(path, "wb").write(bytes(head) + bytes(body))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "dump":
        info = read_locres(sys.argv[2])
        print("version", info["version"], "entries", len(info["entries"]))
        for e in info["entries"]:
            print(f'{e["namespace"]}\t{e["key"]}\t{e["value"]!r}')
    elif cmd == "json":
        info = read_locres(sys.argv[2])
        json.dump(info["entries"], open(sys.argv[3], "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("wrote", sys.argv[3], len(info["entries"]))
