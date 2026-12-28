# a damaged frame: ImageIO hands out an image, but drawing it leaves the pixels empty. Which call notices?
import collections, io, os, platform, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image as P, ImageDraw as D, __version__ as pv
from iio import *
ac = lib('Accelerate')
Prov = f(cg, 'CGImageGetDataProvider', V, V); Copy = f(cg, 'CGDataProviderCopyData', V, V); Len = f(cf, 'CFDataGetLength', L, V)
class Fmt(C.Structure): _fields_ = [('bpc', U), ('bpp', U), ('cs', V), ('info', U), ('version', U), ('decode', V), ('intent', C.c_int32)]
class Buf(C.Structure): _fields_ = [('data', V), ('height', C.c_ulong), ('width', C.c_ulong), ('rowBytes', Z)]
InitW = f(ac, 'vImageBuffer_InitWithCGImage', L, C.POINTER(Buf), C.POINTER(Fmt), V, V, U)
say = lambda *a: print('PROBE', *a, flush=True)
say(platform.platform(), platform.machine(), 'python', platform.python_version(), 'pillow', pv)
R = random.Random(2)
def grad(w, h, k): im = P.new('RGB', (w, h)); im.putdata([((x * 5 + k * 20) % 256, (y * 7) % 256, (x + y + k * 9) % 256) for y in range(h) for x in range(w)]); return im
def enc(fmt, f, **k): b = io.BytesIO(); f[0].save(b, fmt, save_all=True, append_images=f[1:], duration=100, **k); return b.getvalue()
full = [grad(96, 64, i) for i in range(8)]; clear = []
for i in range(8):
    im = P.new('RGBA', (96, 64), (0, 0, 0, 0)); D.Draw(im).ellipse((i * 6, i * 4, i * 6 + 30, i * 4 + 24), (255, i * 30, 0, 255)); clear.append(im)
E = P.new('RGBA', (96, 64), (0, 0, 0, 0)); blink = [clear[0], E, clear[1], E, clear[2]]
S = {'full.gif': enc('gif', full), 'clear.gif': enc('gif', clear, disposal=2), 'blink.gif': enc('gif', blink, disposal=2), 'full.webp': enc('webp', full, lossless=True), 'lossy.webp': enc('webp', full, quality=80), 'clear.webp': enc('webp', clear, lossless=True), 'blink.webp': enc('webp', blink, lossless=True)}
once = options(kCGImageSourceShouldCacheImmediately=True)
def look(data):
    d, s = source(data); Release(d); out = []
    if not s: return out
    for i in range(Count(s)):
        im = At(s, i, None); p = pixels(im) if im else None
        im2 = At(s, i, once); p2 = pixels(im2) if im2 else None
        im3 = At(s, i, None); c = Copy(Prov(im3)) if im3 else None; n = Len(c) if c else -1
        err = None
        if im3:
            sp = Space(); fm = Fmt(8, 32, sp, 3, 0, None, 0); b = Buf(); im4 = At(s, i, None); err = InitW(C.byref(b), C.byref(fm), None, im4, 0); Release(im4); SpRel(sp)
        st = StatusAt(s, i); out.append((p, p2, n, err, st)); [Release(x) for x in (im, im2, im3, c) if x]
    Release(s); return out
good = {n: [x[0] for x in look(d)] for n, d in S.items()}
for n, d in S.items():
    o = look(d); say(f'whole {n:11} {len(o)} images; empty pixels {[int(not any(x[0][2])) for x in o]}; decode at once gives NULL {[int(x[1] is None) for x in o]}, same pixels {all(x[0] == x[1] for x in o)}; copied bytes {sorted(set(x[2] for x in o))}; vImage {sorted(set(x[3] for x in o))}')
t = collections.defaultdict(collections.Counter)
for n, d in S.items():
    for k in range(80):
        b = bytearray(d); at = R.randrange(30, len(b)); b[at] ^= R.randrange(1, 256); o = look(bytes(b))
        for i, (p, p2, c, err, st) in enumerate(o):
            g = good[n][i] if i < len(good[n]) else None
            kind = 'NULL' if p is None else 'right' if p == g else 'empty' if not any(p[2]) else 'wrong'
            t[n][f'{kind}: at once {"NULL" if p2 is None else "same" if p2 == p else "empty" if not any(p2[2]) else "other"}, copy {"NULL" if c == -1 else "ok"}, vImage {err}, status {st}'] += 1
        for i in range(len(o), len(good[n])): t[n]['not counted'] += 1
for n in t:
    say(f'one wrong byte, 80 times, {n}:')
    for k, v in sorted(t[n].items()): say(f'   {v:4} frames {k}')
