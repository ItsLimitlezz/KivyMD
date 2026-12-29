# big.py <version|make> <gif|webp> <width> <height> <frames>: time and peak memory for one large animation, in a fresh process
import logging, os, resource, sys, time
which, ext = sys.argv[1:3]; w, h, n = map(int, sys.argv[3:6]); fn = f'big-{w}x{h}-{n}.{ext}'
if which == 'make':
    from PIL import Image as P
    base = P.radial_gradient('L').resize((w, h)); f = []
    for i in range(n):
        im = base.copy(); im.paste(i % 255, (i * 3 % (w - 40), i * 2 % (h - 40), i * 3 % (w - 40) + 40, i * 2 % (h - 40) + 40)); f.append(im if ext == 'gif' else im.convert('RGB'))
    t = time.time(); f[0].save(fn, ext, save_all=True, append_images=f[1:], duration=50, **({} if ext == 'gif' else dict(method=0, quality=60)))
    print('R made', fn, os.path.getsize(fn) // 1024, 'KB in', round(time.time() - t, 1), 's'); sys.exit()
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
from kivy.core.image import ImageLoader; from kivy.logger import Logger
import kivy.core.image.img_imageio
said = []; h_ = logging.Handler(30); h_.emit = lambda r: said.append(r.getMessage()); Logger.addHandler(h_)
peak = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2
a = peak(); t = time.time(); im = ImageLoader.load(fn, keep_data=True, image_provider='imageio'); t = time.time() - t
print(f'R {which} {fn}: {len(im._data)} frames in {t:.2f} s, peak memory {a:.0f} -> {peak():.0f} MB, warnings: {said}')
