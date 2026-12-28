# extra.py <version>: color profile, unknown chunks, cut-off files, compared with a still image or with the complete file
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
from PIL import Image as P, ImageCms
from kivy.core.image.img_imageio import ImageLoaderImageIO as Mac
import handwebp as H
which = sys.argv[1]; say = lambda *a: print('R', which, *a, flush=True)
def get(d, how='memory'):
    if how == 'file': open('x.webp', 'wb').write(d); return [bytes(x.data) for x in Mac('x.webp', keep_data=True)._data]
    return [bytes(x.data) for x in Mac('m', ext='webp', inline=True, rawdata=io.BytesIO(d), keep_data=True)._data]
def tried(d, how='memory'):
    try: return get(d, how)
    except Exception as e: return type(e).__name__
far = lambda a, b: max(abs(i - j) for i, j in zip(a, b)) if len(a) == len(b) else 999
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(); swap = b'gXYZ'.join(p.replace(b'gXYZ', b'rXYZ') for p in srgb.split(b'rXYZ'))
def pics(alpha, n=5, w=40, h=30):
    r = []
    for i in range(n):
        im = P.new('RGBA', (w, h)); im.putdata([((x * 6 + i * 9) % 256, y * 8 % 256, (x * y + i) % 256, 255 if not alpha else (0, 128, 255, 60)[(x // 5 + y // 5 + i) % 4]) for y in range(h) for x in range(w)]); r.append(im if alpha else im.convert('RGB'))
    return r
def enc(f, **k): b = io.BytesIO(); f[0].save(b, 'webp', **(dict(save_all=True, append_images=f[1:]) if len(f) > 1 else {}), **k); return b.getvalue()
for alpha in (False, True):
    for name, icc in (('no profile', b''), ('sRGB', srgb), ('red and green swapped', swap)):
        f = pics(alpha); k = dict(lossless=True, exact=True, icc_profile=icc or None); a = get(enc(f, **k)); s = [get(enc([x], **k))[0] for x in f]
        say(f'{"transparent" if alpha else "opaque"}, {name}: {len(a)} frames, largest difference to still images', [far(x, y) for x, y in zip(a, s)], 'first pixels', list(a[1][40:48]))
# chunks that nobody knows, with an odd and an even size, before the first frame, between frames and after the last one
d = enc(pics(True), lossless=True); at = d.index(b'ANMF'); last = d.rindex(b'ANMF'); good = get(d)
for n in (0, 1, 2, 7):
    c = H.chunk(b'abcd', b'\xff' * n)
    for name, x in (('before', d[:at] + c + d[at:]), ('between', d[:last] + c + d[last:]), ('after', d + c)):
        x = x[:4] + (len(x) - 8).to_bytes(4, 'little') + x[8:]; r = tried(x); ok = r == good
        if not ok: say(f'an unknown chunk of {n} bytes {name}:', r if isinstance(r, str) else f'{len(r)} frames, equal {[a == b for a, b in zip(r, good)]}')
say('unknown chunks done')
r = tried(d + b'garbage' * 9); say('garbage after the end:', r == good or r if isinstance(r, str) or r == good else f'{len(r)} frames')
# cut-off files: how many frames are left, and are they right?
for name, k in (('lossless', dict(lossless=True)), ('lossy', dict(quality=70))):
    for alpha in (False, True):
        d = enc(pics(alpha), **k); good = get(d); c = {}
        for n in range(0, len(d), 1 if len(d) < 1500 else len(d) // 700):
            r = tried(d[:n], 'file' if n % 3 == 0 else 'memory'); key = r if isinstance(r, str) else f'{len(r)} frames' + ('' if r == good[:len(r)] else ' WRONG'); c[key] = c.get(key, 0) + 1
        say(f'{name}{", transparent" if alpha else ""}: {len(d)} bytes, {len(good)} frames; cut off everywhere:', c)
# a file with EXIF and XMP data (the flags in the header say so, the chunks come after the frames)
f = pics(True); d = enc(f, lossless=True); ex = P.Exif(); ex[271] = 'maker'; ex[274] = 1; e = enc(f, lossless=True, exif=ex.tobytes(), xmp=b'<x:xmpmeta xmlns:x="adobe:ns:meta/"/>', icc_profile=swap)
s = enc(f, lossless=True, icc_profile=swap); say('with EXIF and XMP: chunks', [n for n in (b'EXIF', b'XMP ', b'ICCP') if n in e], 'flags', hex(e[20]), 'the same frames:', tried(e) == get(s))
