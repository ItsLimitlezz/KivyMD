# bad.py <version>: 500 damaged animated webp files: which frames come out? (bad.py compare <a> <b> … : compares the results)
import hashlib, io, json, os, random, sys
def flags(b, at):  # the part of the file a byte belongs to
    p = 12; n = -1
    while p + 8 <= len(b):
        s = int.from_bytes(b[p + 4:p + 8], 'little'); name = b[p:p + 4].decode('latin1')
        if name == 'ANMF':
            n += 1
            if p <= at < p + 8 + s + s % 2:
                if at < p + 8: return n, 'chunk header'
                if at < p + 24: return n, ('place', 'place', 'size', 'size', 'duration', 'flags')[min(5, (at - p - 8) // 3)] if at < p + 23 else 'flags'
                q = p + 24
                while q + 8 <= p + 8 + s:
                    t = int.from_bytes(b[q + 4:q + 8], 'little')
                    if q <= at < q + 8 + t + t % 2: return n, b[q:q + 4].decode('latin1').strip() + (' header' if at < q + 8 else '')
                    q += 8 + t + t % 2
                return n, '?'
        elif p <= at < p + 8 + s + s % 2: return n, name
        p += 8 + s + s % 2
    return n, '-'
def files():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from PIL import Image as P, ImageDraw as D
    def anim(n, w, h, alpha):
        r = []
        for i in range(n):
            im = P.new('RGBA', (w, h), (0, 0, 0, 0) if alpha else (30, 60, 90, 255)); im.paste(P.radial_gradient('L').resize((w // 2, h // 2)).convert('RGBA'), (i * 5, i * 3)); D.Draw(im).ellipse((w // 2 - i * 4, h // 2, w - 4 - i * 4, h - 3), (255, i * 40, 0, 160 if alpha else 255)); r.append(im if alpha else im.convert('RGB'))
        return r
    R = random.Random(11)
    for kind, alpha, k in (('lossless', False, dict(lossless=True)), ('lossless, transparent', True, dict(lossless=True)), ('lossy', False, dict(quality=75)), ('lossy, transparent', True, dict(quality=75))):
        f = anim(6, 64, 48, alpha); b = io.BytesIO(); f[0].save(b, 'webp', save_all=True, append_images=f[1:], **k); d = b.getvalue(); yield kind, d, None
        for i in range(125):
            x = bytearray(d); at = R.randrange(12, len(d)); x[at] ^= R.randrange(1, 256); yield kind, bytes(x), flags(d, at)
if sys.argv[1] != 'compare':
    os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
    from kivy.core.image.img_imageio import ImageLoaderImageIO as Mac
    out = []
    for kind, d, where in files():
        try: r = [('blank' if not any(bytes(x.data)) else hashlib.md5(bytes(x.data)).hexdigest()) for x in Mac('m', ext='webp', inline=True, rawdata=io.BytesIO(d), keep_data=True)._data]
        except Exception as e: r = type(e).__name__
        out.append((kind, where, r))
    json.dump(out, open('bad-' + sys.argv[1] + '.json', 'w')); sys.exit()
say = lambda *a: print('R', *a, flush=True); a, *rest = sys.argv[2:]; A = json.load(open(f'bad-{a}.json'))
for b in rest:
    B = json.load(open(f'bad-{b}.json')); c = {}; ex = {}
    for (kind, where, x), (_, _, y) in zip(A, B):
        if where is None: say(f'{kind}: the whole file {"the same" if x == y else "DIFFERENT"} with {a} and {b}, {len(x)} frames'); continue
        x, y = ([] if isinstance(q, str) else q for q in (x, y)); n = 0
        while n < min(len(x), len(y)) and x[n] == y[n]: n += 1
        key = 'the same' if x == y else f'the same beginning, then {b} has more' if n == len(x) else f'the same beginning, then {a} has more' if n == len(y) else 'different pictures'
        if 'blank' in y and 'blank' not in x: key += ', blank ones'
        c[key] = c.get(key, 0) + 1; ex.setdefault(key, {}); w = f'{kind}: {where[1]}'; ex[key][w] = ex[key].get(w, 0) + 1
    say(f'{a} against {b}, 500 damaged files:', c)
    for k, v in ex.items():
        if k != 'the same': say(f'   {k}:', v)
