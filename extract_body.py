"""Extract all entries from an Apple .dictionary Body.data into Apple Dictionary Development Kit XML."""
import struct, sys, zlib, re

def iter_entries(path):
    with open(path, "rb") as f:
        data = f.read()
    limit = 0x40 + struct.unpack_from("<I", data, 0x40)[0]
    pos = 0x60
    while pos < limit:
        chunk_size = struct.unpack_from("<I", data, pos)[0]
        chunk = data[pos + 4: pos + 4 + chunk_size]
        pos += 4 + chunk_size
        raw = zlib.decompress(chunk[8:])
        i = 0
        while i < len(raw):
            n = struct.unpack_from("<I", raw, i)[0]
            yield raw[i + 4: i + 4 + n]
            i += 4 + n

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    count = 0
    with open(out, "wb") as o:
        o.write(b'<?xml version="1.0" encoding="UTF-8"?>\n'
                b'<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
                b'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n')
        for e in iter_entries(src):
            o.write(e.rstrip(b"\x00\n") + b"\n")
            count += 1
        o.write(b"</d:dictionary>\n")
    print(count, "entries ->", out)
