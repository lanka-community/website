"""Turn an Enfusion .edds texture into a PNG: keep the largest mip and write a plain DDS for Pillow."""
import sys, struct, io
import lz4.block
from PIL import Image

def lz4_chunks(buf):
    size = struct.unpack('<I', buf[:4])[0]; pos = 4; out = bytearray()
    while len(out) < size:
        hdr = struct.unpack('<I', buf[pos:pos+4])[0]; pos += 4
        clen, last = hdr & 0xFFFFFF, hdr >> 31
        dic = bytes(out[-65536:])
        part = lz4.block.decompress(buf[pos:pos+clen], uncompressed_size=65536, dict=dic)
        out += part; pos += clen
        if last: break
    assert len(out) == size, (len(out), size)
    return bytes(out)

def convert(src, dst):
    d = open(src, 'rb').read()
    assert d[:4] == b'DDS '
    flags_dx10 = d[84:88] == b'DX10'
    hdr_len = 4 + 124 + (20 if flags_dx10 else 0)
    mips = struct.unpack('<I', d[28:32])[0] or 1
    pos = hdr_len; blocks = []
    for _ in range(mips):
        blocks.append((d[pos:pos+4], struct.unpack('<I', d[pos+4:pos+8])[0])); pos += 8
    for tag, ln in blocks[:-1]: pos += ln          # smallest mips first; the largest is last
    tag, ln = blocks[-1]; data = d[pos:pos+ln]
    if tag == b'LZ4 ': data = lz4_chunks(data)
    hdr = bytearray(d[:hdr_len])
    struct.pack_into('<I', hdr, 28, 1)              # one mip
    hdr[44:48] = b'\0\0\0\0'                        # clear the ENF1 mark in the reserved field
    img = Image.open(io.BytesIO(bytes(hdr) + data)); img.load()
    img.save(dst); return img.size

if __name__ == '__main__':
    # Usage: edds2png.py <file.edds>...  writes <file>.png next to each file
    for src in sys.argv[1:]:
        dst = src.rsplit('.', 1)[0] + '.png'
        try: print(dst, convert(src, dst))
        except Exception as e: print('FAIL', src, e)
