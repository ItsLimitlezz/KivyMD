# all.py <version> <what>: checks of the Mac/iOS loader; needs kivy, Pillow and the loader to test as kivy.core.image.img_imageio
import glob, io, json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
from PIL import Image as P, ImageDraw as D
if os.environ.get('LOADER'): import importlib, kivy.core.image; Mac = importlib.import_module(os.environ['LOADER']).ImageLoaderImageIO
else: from kivy.core.image.img_imageio import ImageLoaderImageIO as Mac
from kivy.core.image.img_pil import ImageLoaderPIL as Pil
which, what = sys.argv[1:3]
say = lambda *a: print('R', which, *a, flush=True)
def rgba(d): b = bytes(d.data); n = len(b) // (d.width * d.height); return (d.width, d.height, b if n == 4 else b''.join(b[i:i + 3] + b'\xff' for i in range(0, len(b), 3)))
def get(cls, data, ext, how='memory'):
    if how == 'memory': l = cls('m', ext=ext, inline=True, rawdata=io.BytesIO(data), keep_data=True)
    else: open('x.' + ext, 'wb').write(data); l = cls('x.' + ext, keep_data=True)
    return [rgba(d) for d in l._data]
def same(a, b):  # the color of a transparent pixel doesn't matter
    return a[:2] == b[:2] and (a[2] == b[2] or all(a[2][i:i + 4] == b[2][i:i + 4] or a[2][i + 3] == b[2][i + 3] == 0 for i in range(0, len(a[2]), 4)))
def enc(fmt, f, **k): b = io.BytesIO(); f[0].save(b, fmt, save_all=True, append_images=f[1:], duration=100, **k); return b.getvalue()
def moving(n, size, **k):
    f = []
    for i in range(n):
        im = P.radial_gradient('L').resize((size, size)).convert('RGB'); D.Draw(im).rectangle((i, i // 2, i + size // 8, i // 2 + size // 8), (255, i % 256, 0)); f.append(im)
    return f
if what == 'frames':
    keep = {}
    for fn in sorted(glob.glob('pics/*')) + ['kivy-image-loading.gif', 'kivy-simple_cv_joint_animated.gif']:
        data = open(fn, 'rb').read(); ext = fn.split('.')[-1]; r = []
        for how in ('file', 'memory'):
            try: a = get(Mac, data, ext, how)
            except Exception as e: a = f'{type(e).__name__}: {e}'
            r.append(a)
        keep[fn] = r[0] if isinstance(r[0], str) else [(w, h, b.hex()) for w, h, b in r[0]]
        try: p = get(Pil, data, ext)
        except Exception as e: p = f'{type(e).__name__}'
        a = r[0]; n = lambda x: x if isinstance(x, str) else len(x)
        s = '' if isinstance(a, str) or isinstance(p, str) else 'as Pillow' if len(a) == len(p) and all(map(same, a, p)) else f'{sum(map(same, a, p))} of {min(len(a), len(p))} frames as Pillow'
        say(f'{fn:36} {n(a)} frames, Pillow {n(p)}; {s}; from memory {"the same" if r[0] == r[1] else "DIFFERENT"}')
    json.dump(keep, open(which + '.json', 'w'))
elif what == 'hand':
    import handgif
    c = dict(mac=0, pil=0, frames=0, files=0, macfiles=0); ex = []
    for seed in range(400):
        data, want, fr = handgif.some(seed); w = [(24, 18, x) for x in want]; a = get(Mac, data, 'gif'); p = get(Pil, data, 'gif')
        c['files'] += 1; c['frames'] += len(w); ok = [i < len(a) and same(a[i], w[i]) for i in range(len(w))]; c['mac'] += sum(ok); c['pil'] += sum(i < len(p) and same(p[i], w[i]) for i in range(len(w))); good = all(ok) and len(a) == len(w); c['macfiles'] += good
        if not good and len(ex) < 6: ex.append((seed, len(a), len(w), ok.index(False) if False in ok else None, [(f['how'], f['clear'], f['own'], f['mixed'], (f['x'], f['y'], f['w'], f['h'])) for f in fr]))
    say('gif files made by hand', c); [say('   not as expected:', *e) for e in ex]
elif what == 'bad':
    f = moving(6, 64)
    for ext, data in (('gif', enc('gif', f)), ('webp', enc('webp', f, lossless=True)), ('webp', enc('webp', f, quality=80))):
        good = get(Mac, data, ext); r = []
        for cut in (0, 10, 30, 50, 70, 90, 98, 100):
            for how in ('file', 'memory'):
                try: a = get(Mac, data[:len(data) * cut // 100], ext, how); r.append(f'{cut}%: {len(a)}{"" if a == good[:len(a)] else " WRONG"}')
                except Exception as e: r.append(f'{cut}%: {type(e).__name__}')
        say(f'cut off {ext} ({len(data)} bytes, {len(good)} frames), file and memory:', ', '.join(r))
        import random; R = random.Random(3); c = {}
        for k in range(300):
            b = bytearray(data); at = R.randrange(40, len(b)); b[at] ^= R.randrange(1, 256)
            try: a = get(Mac, bytes(b), ext); x = 'all frames' if len(a) == len(good) else 'fewer frames'; blank = sum(not any(q[2]) for q in a); x += f', {"some blank" if blank else "none blank"}'
            except Exception as e: x = type(e).__name__
            c[x] = c.get(x, 0) + 1
        say(f'one wrong byte in {ext}, 300 times:', dict(sorted(c.items())))
elif what == 'speed':
    import statistics
    big = P.effect_noise((2000, 1500), 60).convert('RGB'); L = [(f'still {n} {e}', e, enc(e, [im]) if e != 'jpeg' else (lambda b: (im.save(b, 'jpeg'), b.getvalue())[1])(io.BytesIO())) for n, im in (('32x32', big.resize((32, 32))), ('500x500', big.resize((500, 500))), ('2000x1500', big)) for e in ('png', 'jpeg')]
    for n in (15, 30, 60, 120, 240):
        f = moving(n, 500); L += [(f'{n} frames of 500x500', 'gif', enc('gif', f)), (f'{n} frames of 500x500 (lossy)', 'webp', enc('webp', f, quality=80))] + ([(f'{n} frames of 500x500 (lossless)', 'webp', enc('webp', f, lossless=True))] if n in (60, 120) else [])
    for name, ext, data in L:
        r = []
        for cls in (Mac, Pil):
            b = []; end = time.perf_counter() + (.6 if name.startswith('still') else .3)
            while len(b) < 2 or (time.perf_counter() < end and len(b) < 60): t = time.perf_counter(); k = len(cls('m', ext=ext, inline=True, rawdata=io.BytesIO(data), keep_data=True)._data); b.append(time.perf_counter() - t)
            r.append(f'{cls.__name__[11:]} {k} frames {min(b) * 1000:.2f} ms')
        say('speed', name, ext, '|', *r)
elif what == 'gil':
    for ext, data in (('gif', enc('gif', moving(60, 500))), ('webp', enc('webp', moving(120, 500), quality=80))):
        for cls in (Mac, Pil):
            done = []; gap = 0; go = threading.Event()
            def work(): go.wait(); time.sleep(.05); s = time.perf_counter(); n = len(cls('m', ext=ext, inline=True, rawdata=io.BytesIO(data), keep_data=True)._data); done.extend((n, time.perf_counter() - s))
            T = threading.Thread(target=work); T.start(); go.set(); last = time.perf_counter()
            while T.is_alive(): time.sleep(.001); n = time.perf_counter(); gap = max(gap, n - last); last = n
            say(f'loading {ext} in a thread ({done[0]} frames, {done[1] * 1000:.0f} ms) with {cls.__name__[11:]}: the main thread waited at most {gap * 1000:.0f} ms')
elif what == 'mem':
    import resource
    rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    f = moving(8, 64); S = [('gif', enc('gif', f)), ('webp', enc('webp', f, quality=80)), ('png', enc('png', f[:1]))]
    def loop(n, ext, data, how):
        for _ in range(n): get(Mac, data, ext, how)
    for ext, data in S:
        for how in ('file', 'memory'):
            for where in ('main', 'thread'):
                r = []
                for n in (300, 2000):
                    if where == 'main': loop(n, ext, data, how)
                    else: T = threading.Thread(target=loop, args=(n, ext, data, how)); T.start(); T.join()
                    r.append(rss())
                say(f'memory: {ext} from {how} in the {where} thread, 2000 more loads: +{r[1] - r[0]:.1f} MB')
elif what == 'leak':
    f = moving(8, 64); S = [('gif', enc('gif', f)), ('webp', enc('webp', f, quality=80)), ('png', enc('png', f[:1]))]
    for ext, data in S:
        for how in ('file', 'memory'):
            for _ in range(200): get(Mac, data, ext, how)
elif what == 'webps':
    import handwebp
    far = lambda a, b: 999 if len(a) != len(b) else max((abs(i - j) for i, j in zip(a, b)), default=0)
    keep = {}
    for lossy in (False, True):
        c = {}; p = {}; wrong = 0
        for seed in range(240):
            data, want, fr = handwebp.some(seed, lossy=lossy); a = get(Mac, data, 'webp'); keep[f'{seed}-{lossy}'] = [x[2].hex() for x in a]
            if len(a) != len(want): wrong += 1; continue
            if lossy: continue
            for x, y in zip(a, want): d = far(x[2], y); k = '0' if d == 0 else '1-3' if d < 4 else '4 or more'; c[k] = c.get(k, 0) + 1
        say('webp files made by hand,', 'lossy:' if lossy else 'lossless:', f'{wrong} of 240 with another number of frames;', f'largest difference to my own drawing, frames: {c}' if c else '')
    json.dump(keep, open(which + '-webps.json', 'w'))
elif what == 'hurt':  # damaged still pictures: what comes out, to compare old and new
    import hashlib, random
    im = moving(3, 48)[2]; rgb = {}; S = {}
    for e in ('png', 'jpeg', 'webp', 'bmp', 'tiff', 'gif', 'ico'):
        b = io.BytesIO(); im.save(b, e); S[e] = b.getvalue()
    b = io.BytesIO(); a = im.convert('RGBA'); a.putalpha(im.convert('L')); a.save(b, 'webp', lossless=True); S['webp a'] = b.getvalue()
    for e, data in S.items():
        R = random.Random(5); r = []
        for k in range(300):
            b = bytearray(data); b[R.randrange(len(b))] ^= R.randrange(1, 256)
            if k % 3 == 0: b = b[:R.randrange(1, len(b))]
            try: a = get(Mac, bytes(b), e.split()[0]); r.append('blank' if not any(a[0][2]) else hashlib.md5(repr(a).encode()).hexdigest())
            except Exception as x: r.append(type(x).__name__)
        rgb[e] = r
    json.dump(rgb, open(which + '-hurt.json', 'w'))
elif what == 'threads':
    f = moving(9, 96); S = [('gif', enc('gif', f)), ('webp', enc('webp', f, quality=80)), ('webp', enc('webp', f, lossless=True)), ('png', enc('png', f[:1])), ('tiff', enc('tiff', f[:1]))]; good = [get(Mac, d, e) for e, d in S]; bad = []; n = [0]
    def work(k):
        end = time.perf_counter() + 8
        while time.perf_counter() < end:
            for i, (e, d) in enumerate(S):
                try: ok = get(Mac, d, e) == good[i]
                except Exception as x: ok = False; bad.append(repr(x))
                n[0] += 1
                if not ok: bad.append(e)
    T = [threading.Thread(target=work, args=(k,)) for k in range(6)]; [t.start() for t in T]; [t.join() for t in T]
    say(f'six threads at once: {n[0]} loads, {len(bad)} wrong', bad[:4])
elif what == 'real':
    from PIL import ImageChops as C, ImageFilter
    import random
    def video(n, w, h):
        a = P.effect_noise((w, h), 90).filter(ImageFilter.GaussianBlur(3)); b = P.linear_gradient('L').resize((w, h)); c = P.radial_gradient('L').resize((w, h)); return [P.merge('RGB', (C.offset(a, i * 3, i), C.offset(b, 0, i * 2), C.offset(c, -i * 4, 0))) for i in range(n)]
    def sticker(n):
        r = []
        for i in range(n): im = P.new('RGBA', (512, 512), (0, 0, 0, 0)); d = D.Draw(im); d.ellipse((60 + i, 80, 380 + i, 400), (255, 200, 0, 255)); d.ellipse((150 + i, 180, 190 + i, 220 + i % 9), (0, 0, 0, 255)); d.ellipse((250 + i, 180, 290 + i, 220 + i % 9), (0, 0, 0, 255)); d.arc((140 + i, 220, 300 + i, 340), 20, 160, (120, 0, 0, 255), 12); r.append(im)
        return r
    L = [(f'video-like, {n} frames of 480x270', enc('webp', video(n, 480, 270), quality=75)) for n in (15, 30, 60, 120)] + [(f'sticker, {n} frames of 512x512', enc('webp', sticker(n), quality=80)) for n in (30, 90)]
    for name, data in L:
        r = []; q = []
        for cls in (Mac, Pil):
            b = []
            for _ in range(2): t = time.perf_counter(); k = cls('m', ext='webp', inline=True, rawdata=io.BytesIO(data), keep_data=True)._data; b.append(time.perf_counter() - t)
            r.append(f'{cls.__name__[11:]} {len(k)} frames {min(b) * 1000:.0f} ms'); q.append([rgba(x) for x in k])
        far = max(max(abs(a[2][i] - (b[2][i] if i % 4 == 3 else round(b[2][i] * b[2][i | 3] / 255))) for i in range(0, len(b[2]), 97)) for a, b in zip(*q))
        say('webp', name, f'({len(data) // 1024} KB) |', *r, f'| largest difference {far}')
elif what == 'empty':
    try: say('empty data:', len(get(Mac, b'', 'png')))
    except Exception as e: say('empty data:', type(e).__name__, e)
