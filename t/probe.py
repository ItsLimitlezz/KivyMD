# what does ImageIO return for whole, cut off and damaged animations; who keeps the data; what makes webp slow
import collections, io, os, platform, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image as P, ImageDraw as D, __version__ as pv
from iio import *
say = lambda *a: print('PROBE', *a, flush=True)
say(platform.platform(), platform.machine(), 'python', platform.python_version(), 'pillow', pv)
R = random.Random(1)
def noise(w, h): return P.frombytes('RGB', (w, h), R.randbytes(w * h * 3))
def grad(w, h, k): im = P.new('RGB', (w, h)); im.putdata([((x * 5 + k * 20) % 256, (y * 7) % 256, (x + y + k * 9) % 256) for y in range(h) for x in range(w)]); return im
def enc(fmt, f, **k): b = io.BytesIO(); f[0].save(b, fmt, save_all=True, append_images=f[1:], duration=100, **k); return b.getvalue()
full = [grad(96, 64, i) for i in range(8)]
part = []
for i in range(8):
    im = grad(96, 64, 0); im.paste(noise(30, 20), (i * 7, i * 5)); part.append(im)
clear = []
for i in range(8):
    im = P.new('RGBA', (96, 64), (0, 0, 0, 0)); D.Draw(im).ellipse((i * 6, i * 4, i * 6 + 30, i * 4 + 24), (255, i * 30, 0, 255)); clear.append(im)
S = {'full.gif': enc('gif', full), 'part.gif': enc('gif', part), 'clear.gif': enc('gif', clear, disposal=2), 'full.webp': enc('webp', full, lossless=True), 'part.webp': enc('webp', part, lossless=True), 'lossy.webp': enc('webp', full, quality=80), 'clear.webp': enc('webp', clear, lossless=True), 'full.png': enc('png', full), 'pages.tiff': enc('tiff', full)}
b = io.BytesIO(); full[0].resize((64, 64)).save(b, 'ico', sizes=[(16, 16), (32, 32), (64, 64)]); S['sizes.ico'] = b.getvalue()
good = {}
for n, data in S.items():
    t, st, out = read(data); good[n] = [p for _, _, p in out]
    say(f'whole {n:11} {len(data):6} bytes, type {t}, status {st}, {len(out)} images, their status before/after drawing {sorted(set((a, b) for a, b, _ in out))}, sizes {sorted(set(p[:2] for _, _, p in out if p))}')
def code(n, i, p):
    g = good[n]
    if p is None: return 'NULL'
    if i < len(g) and p == g[i]: return 'ok'
    if not any(p[2]): return 'zero'
    if i and p == g[i - 1]: return 'prev'
    if p[:2] != g[i][:2]: return f'size{p[:2]}'
    m = p[0] * p[1]; same = sum(p[2][k:k + 4] == g[i][2][k:k + 4] for k in range(0, m * 4, 4)); z = sum(not any(p[2][k:k + 4]) for k in range(0, m * 4, 4)); pr = sum(p[2][k:k + 4] == g[i - 1][2][k:k + 4] for k in range(0, m * 4, 4)) if i else 0
    return f'{same * 100 // m}%right/{pr * 100 // m}%prev/{z * 100 // m}%zero'
for n in ('full.gif', 'part.gif', 'clear.gif', 'full.webp', 'part.webp', 'lossy.webp'):
    data = S[n]
    for k in list(range(2, 25, 2)) + [24.5]:
        cut = data[:int(len(data) * k / 25)]; t, st, out = read(cut)
        say(f'cut {n:10} {k * 4:5}% status {st} count {len(out)}', ' '.join(f'{a}/{b}:{code(n, i, p)}' for i, (a, b, p) in enumerate(out)))
for n in ('full.gif', 'part.gif', 'clear.gif', 'full.webp', 'part.webp', 'lossy.webp'):
    data = S[n]; c = collections.Counter(); ex = {}
    for k in range(60):
        b = bytearray(data); at = R.randrange(60, len(b)); b[at] ^= R.randrange(1, 256); t, st, out = read(bytes(b))
        r = []
        for i in range(len(good[n])):
            if i >= len(out): r.append('missing'); continue
            a, z, p = out[i]; x = code(n, i, p); r.append((x if x in ('ok', 'NULL', 'zero', 'prev') else 'wrong') + f'({a},{z})')
        for x in set(r): c[x] += 1; ex.setdefault(x, (at, ' '.join(r)))
    say(f'one wrong byte, {n}, 60 times: files with', dict(c))
    for x, (at, r) in ex.items():
        if not x.startswith('ok'): say(f'   example {x} at {at} of {len(data)}: {r}')
for n in S:
    d, s = source(S[n]); a = Refs(d); ims = [At(s, i, None) for i in range(Count(s))]; [pixels(i) for i in ims if i]; b1 = Refs(d); [Release(i) for i in ims if i]; Release(s); say(f'who keeps the data of {n}: references with the source {a}, with the images {b1}, after releasing them {Refs(d)}'); Release(d)
def big(n, lossless):
    f = []
    for i in range(n):
        im = P.new('RGB', (500, 500), (30, 60, 90)); D.Draw(im).rectangle((i, i // 2, i + 20, i // 2 + 20), (255, i, 0)); f.append(im)
    return enc('webp', f, lossless=lossless), enc('gif', f)
for n in (30, 60, 120):
    webp, gif = big(n, True)
    for name, data in (('webp', webp), ('gif', gif)):
        r = []
        for how in ('plain', 'hold the last image', 'hold all images', 'no cache', 'cache', 'cache at once', 'new source for each', 'pillow'):
            best = 1e9
            for _ in range(2):
                t = time.perf_counter()
                if how == 'pillow':
                    im = P.open(io.BytesIO(data))
                    for i in range(im.n_frames): im.seek(i); im.convert('RGBA').tobytes()
                else:
                    opt = {'no cache': dict(kCGImageSourceShouldCache=False), 'cache': dict(kCGImageSourceShouldCache=True), 'cache at once': dict(kCGImageSourceShouldCacheImmediately=True)}.get(how); o = options(**opt) if opt else None
                    d, s = source(data); keep = []; m = Count(s)
                    for i in range(m):
                        if how == 'new source for each': Release(s); Release(d); d, s = source(data); Count(s)
                        im = At(s, i, o); pixels(im)
                        if how == 'hold all images': keep.append(im)
                        elif how == 'hold the last image':
                            if keep: Release(keep.pop())
                            keep.append(im)
                        else: Release(im)
                    [Release(x) for x in keep]; Release(s); Release(d)
                best = min(best, time.perf_counter() - t)
            r.append(f'{how} {best * 1000:.0f}')
        say(f'{name} {n} frames of 500x500, ms:', ', '.join(r))
