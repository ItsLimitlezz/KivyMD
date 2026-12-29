# play.py big <gif|webp> <frames> <limit> | same | hurt | leak
import io, os, random, resource, sys, time, gc
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
from kivy.config import Config
from kivy.core.image import ImageLoader
import kivy.core.image.img_imageio
from PIL import Image as P, ImageDraw as D
Mac = ImageLoader.loaders_by_name['imageio']
say = lambda *a: print('R', *a, flush=True)
peak = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2
def lim(v): Config.set('image', 'max_animation_size', v)
def enc(fmt, f, **k): b = io.BytesIO(); f[0].save(b, fmt, save_all=True, append_images=f[1:], duration=100, **k); return b.getvalue()
def pics(n, w, h, mode, seed):
    r = random.Random(seed); f = []; im = P.new(mode, (w, h))
    for i in range(n):
        im = im.copy(); x, y = r.randrange(w), r.randrange(h); c = tuple(r.randrange(256) for _ in mode)
        D.Draw(im).rectangle((x, y, x + r.randrange(1, w), y + r.randrange(1, h)), c); f.append(im)
    return f
def load(data, ext, how, limit):
    lim(limit)
    if how == 'memory': return Mac('m', ext=ext, inline=True, rawdata=io.BytesIO(data), keep_data=True)
    fn = 'y.' + ext; open(fn, 'wb').write(data); l = Mac(fn, keep_data=True); os.unlink(fn); return l
def raw(d): return (d.size, d.fmt, bytes(d.data))
what = sys.argv[1]
if what == 'big':
    ext, n, limit = sys.argv[2:]; fn = f'big-1920x1080-{n}.{ext}'
    a = peak(); t = time.time(); im = Mac(fn, keep_data=True); t = time.time() - t; b = peak(); times = []
    if im._read_frames:
        for _ in range(2):
            it = iter(im._read_frames()); u = time.time()
            for f in it: times.append(time.time() - u); u = time.time()
        times.sort()
    say(f'{fn} limit {limit}: loaded in {t:.2f} s, peak {a:.0f} -> {b:.0f} MB; {len(im._data)} frames', f'played {len(times)}: median {times[len(times) // 2] * 1000:.1f} ms, longest {times[-1] * 1000:.1f} ms, peak {peak():.0f} MB' if times else '')
elif what == 'same':
    ok = n = 0
    for seed in range(60):
        ext = ('gif', 'webp')[seed % 2]; mode = ('RGB', 'RGBA')[seed // 2 % 2]
        data = enc(ext, pics(9, 300 + seed, 200 + seed * 2, mode, seed), **({} if ext == 'gif' else dict(lossless=seed % 4 < 2)))
        for how in ('file', 'memory'):
            a = load(data, ext, how, '0'); b = load(data, ext, how, '1'); n += 1
            want = [raw(d) for d in a._data]
            ok += b._read_frames is not None and len(b._data) == len(want) and raw(b._data[0]) == want[0] and all([raw(d) for d in b._read_frames()] == want for _ in range(2))
    say(f'same frames as with all of them loaded at once: {ok} of {n}')
elif what == 'hurt':
    ok = n = 0; kinds = {}; r = random.Random(7)
    base = {e: enc(e, pics(8, 260, 260, 'RGB', 3), **({} if e == 'gif' else dict(lossless=True))) for e in ('gif', 'webp')}
    for i in range(400):
        ext = ('gif', 'webp')[i % 2]; d = bytearray(base[ext])
        if i % 4 < 2: d = d[:r.randrange(60, len(d))]
        else:
            for _ in range(r.randrange(1, 6)): d[r.randrange(40, len(d))] = r.randrange(256)
        res = []
        for limit in ('0', '1'):
            try:
                l = load(bytes(d), ext, 'memory', limit)
                res.append([raw(x) for x in (l._read_frames() if l._read_frames else l._data)])
            except Exception as e: res.append(type(e).__name__)
        n += 1; ok += res[0] == res[1]; k = res[0] if isinstance(res[0], str) else len(res[0]); kinds[(ext, k)] = kinds.get((ext, k), 0) + 1
    say(f'damaged files with the same result: {ok} of {n}', sorted(kinds.items(), key=str))
elif what == 'leak':
    now = lambda: int(os.popen(f'ps -o rss= -p {os.getpid()}').read()) // 1024
    for ext in ('gif', 'webp'):
        l = load(enc(ext, pics(9, 600, 600, 'RGB', 1)), ext, 'file', '1'); s = []
        for i in range(301):
            it = iter(l._read_frames()); next(it); next(it); del it
            if i % 100 == 0: gc.collect(); s.append(now())
        say(f'{ext}: memory after 0, 100, 200, 300 animations that were left after two frames: {s} MB')
