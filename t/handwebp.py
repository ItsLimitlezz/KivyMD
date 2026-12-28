# animated webp files put together by hand: frames at any place, with and without blending and clearing. And what they should look like (colors multiplied by alpha, as the Mac loader gives them).
import io, random
from PIL import Image as P
n3 = lambda v: v.to_bytes(3, 'little')
def chunk(name, d): return name + len(d).to_bytes(4, 'little') + d + b'\0' * (len(d) % 2)
def make(w, h, frames):
    out = chunk(b'VP8X', bytes([0x12, 0, 0, 0]) + n3(w - 1) + n3(h - 1)) + chunk(b'ANIM', bytes(6))
    for f in frames:
        b = io.BytesIO(); f['im'].save(b, 'webp', lossless=f['lossless'], quality=90, exact=True); d = b.getvalue()[12:]
        if d[:4] == b'VP8X': d = d[18:]
        out += chunk(b'ANMF', n3(f['x'] // 2) + n3(f['y'] // 2) + n3(f['im'].width - 1) + n3(f['im'].height - 1) + n3(100) + bytes([(0 if f['blend'] else 2) | f['clear']]) + d)
    out = b'WEBP' + out
    return b'RIFF' + len(out).to_bytes(4, 'little') + out
def look(w, h, frames):
    c = [(0, 0, 0, 0)] * (w * h); r = []
    for f in frames:
        px = f['im'].load(); W, H = f['im'].size
        for y in range(H):
            for x in range(W):
                q = px[x, y]; q = q if len(q) == 4 else (*q, 255); a = q[3]; q = (*(v * a / 255 for v in q[:3]), a); k = (f['y'] + y) * w + f['x'] + x
                c[k] = tuple(s + d * (255 - a) / 255 for s, d in zip(q, c[k])) if f['blend'] else q
        r.append(bytes(min(255, round(v)) for p in c for v in p))
        if f['clear']:
            for y in range(H): k = (f['y'] + y) * w + f['x']; c[k:k + W] = [(0, 0, 0, 0)] * W
    return r
def some(seed, w=26, h=18, lossy=False):
    R = random.Random(seed); fr = []; semi = seed % 2
    for i in range(R.randrange(2, 7)):
        full = i == 0 and R.random() < .5; fw, fh = (w, h) if full else (R.randrange(1, w + 1), R.randrange(1, h + 1)); x, y = (0, 0) if full else (R.randrange((w - fw) // 2 + 1) * 2, R.randrange((h - fh) // 2 + 1) * 2)
        im = P.new('RGBA', (fw, fh)); px = im.load(); a, b, c = R.randrange(1, 40), R.randrange(1, 40), R.randrange(256); solid = R.random() < .25
        for v in range(fh):
            for u in range(fw): px[u, v] = ((u * a + c) % 256, (v * b) % 256, (u * v + i * 40) % 256, 255 if solid else R.choice((0, 255, 255, 128, 200, 30)) if semi else R.choice((0, 255, 255)))
        fr.append(dict(im=im.convert('RGB') if solid else im, x=x, y=y, blend=R.random() < .6, clear=int(R.random() < .4), lossless=not lossy))
    return make(w, h, fr), look(w, h, fr), fr
