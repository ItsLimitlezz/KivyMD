# versions of the loader with the memory limit (v/lim) with one part undone
import os, shutil
S = open('v/lim/img_imageio.pyx').read()
M = {
 'l1-no-gif-limit': ("            if index == 0 and is_too_large(count, width, height, name):\n                break\n", ""),
 'l2-no-webp-limit': ("        del images[1:]\n", "        pass\n"),
 'l3-less': ("size <= MAX_ANIMATION_SIZE", "size < MAX_ANIMATION_SIZE"),
 'l4-silent': ("    Logger.warning(\n", "    str(\n"),
 'l5-one-frame': ("    if count == 1 or size <=", "    if size <="),
 'l6-no-name-memory': ("load_animated_webp(data, self.filename)", "load_animated_webp(data)"),
 'l7-no-name-file': ("load_image_data(filename.encode('utf-8'), None, filename)", "load_image_data(filename.encode('utf-8'))"),
 'l8-stream-name': ("load_image_data(None, data, self.filename)", "load_image_data(None, data, filename)"),
}
for n, (a, b) in M.items():
    assert S.count(a) == 1, (n, S.count(a)); d = 'v/' + n; os.makedirs(d, exist_ok=True)
    for f in ('img_imageio_implem.h', 'img_imageio_implem.mm', 'setup.py'): shutil.copy('v/lim/' + f, d)
    open(d + '/img_imageio.pyx', 'w').write(S.replace(a, b))
print(len(M), 'versions')
