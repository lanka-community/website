"""Unpack the files whose path starts with a prefix from the .pak archives of the game."""
import sys, os, struct, zlib, glob

def table(f, size):
    f.seek(0); h = f.read(12)
    assert h[:4] == b'FORM' and h[8:] == b'PAC1'
    at = 12
    while size - at >= 8:
        f.seek(at); m, s = f.read(4), struct.unpack('>I', f.read(4))[0]
        if m == b'FILE': return f.read(s)
        at += 8 + s
    return None

def walk(t):
    files, pos = [], 0
    def head():
        nonlocal pos
        kind, n = t[pos], t[pos+1]; name = t[pos+2:pos+2+n].decode('utf-8', 'replace'); pos += 2 + n
        return kind, name
    def children(count, path):
        nonlocal pos
        for _ in range(count):
            kind, name = head(); p = f"{path}/{name}" if path else name
            if kind == 0:
                c = struct.unpack('<I', t[pos:pos+4])[0]; pos += 4; children(c, p)
            else:
                off, comp, ln = struct.unpack('<III', t[pos:pos+12]); flag = t[pos+18]; pos += 24
                files.append((p, off, comp, ln, flag))
    kind, _ = head(); c = struct.unpack('<I', t[pos:pos+4])[0]; pos += 4
    children(c, '')
    return files

def extract(game, prefixes, out):
    """Write every file whose path starts with one of `prefixes` from the .pak archives in
    `game` into `out`, under its path in the archive. Return the paths written."""
    prefixes = tuple(p.lower() for p in prefixes)
    written = []
    for pak in sorted(glob.glob(os.path.join(game, 'addons', '**', '*.pak'), recursive=True)):
        size = os.path.getsize(pak)
        with open(pak, 'rb') as f:
            t = table(f, size)
            if not t: continue
            for p, off, comp, ln, flag in walk(t):
                if not p.lower().startswith(prefixes): continue
                f.seek(off); data = f.read(comp if flag else ln)
                if flag: data = zlib.decompress(data)
                dst = os.path.join(out, p); os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'wb').write(data); written.append(p)
    return written

if __name__ == '__main__':
    # Usage: extract.py <game-folder> <path-prefix> <out-folder>
    for p in extract(sys.argv[1], [sys.argv[2]], sys.argv[3]):
        print(p)
