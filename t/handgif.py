# gif files written by hand: frames at any place, every way to clear them, transparent and interlaced frames, own palettes. And what they should look like.
import random
PAL = [(i * 2, (i * 5) % 256, 255 - i * 2) for i in range(128)]; PAL2 = [(255 - i * 2, (i * 3) % 256, (i * 7) % 256) for i in range(128)]
def lzw(px):
    out = bytearray()
    for i in range(0, len(px), 120): out.append(128); out += px[i:i + 120]
    out.append(129); r = bytearray([7])
    for i in range(0, len(out), 255): b = out[i:i + 255]; r.append(len(b)); r += b
    return bytes(r + b'\0')
def rows(h): return [*range(0, h, 8), *range(4, h, 8), *range(2, h, 4), *range(1, h, 2)]
def le(*v): return b''.join(x.to_bytes(2, 'little') for x in v)
def pal(p): return b''.join(bytes(c) for c in p)
def make(w, h, frames):
    out = b'GIF89a' + le(w, h) + bytes([0xF6, 0, 0]) + pal(PAL) + b'\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0'
    for f in frames:
        t = f['clear']; out += bytes([0x21, 0xF9, 4, f['how'] << 2 | (t is not None)]) + le(10) + bytes([t or 0, 0])
        out += b'\x2c' + le(f['x'], f['y'], f['w'], f['h']) + bytes([(0x86 if f['own'] else 0) | (0x40 if f['mixed'] else 0)]) + (pal(PAL2) if f['own'] else b'')
        px = f['px']; out += lzw(px if not f['mixed'] else b''.join(px[y * f['w']:(y + 1) * f['w']] for y in rows(f['h'])))
    return out + b'\x3b'
def look(w, h, frames):
    c = bytearray(w * h * 4); r = []
    for f in frames:
        before = bytes(c); p = PAL2 if f['own'] else PAL
        for y in range(f['h']):
            for x in range(f['w']):
                i = f['px'][y * f['w'] + x]
                if i != f['clear']: k = ((f['y'] + y) * w + f['x'] + x) * 4; c[k:k + 4] = bytes((*p[i], 255))
        r.append(bytes(c))
        if f['how'] == 3: c = bytearray(before)
        elif f['how'] == 2:
            for y in range(f['h']): k = ((f['y'] + y) * w + f['x']) * 4; c[k:k + f['w'] * 4] = bytes(f['w'] * 4)
    return r
def some(seed, w=24, h=18):
    R = random.Random(seed); fr = []
    for i in range(R.randrange(2, 7)):
        full = i == 0 and R.random() < .6
        fw, fh = (w, h) if full else (R.randrange(1, w + 1), R.randrange(1, h + 1)); x, y = (0, 0) if full else (R.randrange(w - fw + 1), R.randrange(h - fh + 1))
        a, b = R.randrange(1, 9), R.randrange(1, 9)
        fr.append(dict(x=x, y=y, w=fw, h=fh, how=R.choice((0, 1, 1, 2, 2, 3)), clear=R.choice((None, 5, 40)), own=R.random() < .3, mixed=R.random() < .3, px=bytes(((k % fw) * a + k // fw * b + i * 9) % (R.choice((60, 128))) for k in range(fw * fh))))
    return make(w, h, fr), look(w, h, fr), fr
