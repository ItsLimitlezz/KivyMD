# where this ran, and what the loader of the nightly build and the new one do with the same files
import io, os, platform, sys
from kivy.core.image import ImageLoader

def test_info():
    import kivy, kivy.core.image.img_imageio as old, kivyimageio.img_imageio as new
    from PIL import Image as P, __version__ as pv
    print('\nIOS', platform.platform(), sys.platform, platform.machine(), getattr(platform, 'ios_ver', lambda: '')(), 'python', platform.python_version(), 'kivy', kivy.__version__, 'pillow', pv)
    print('IOS loaders', [x.__name__ for x in ImageLoader.loaders])
    print('IOS types', sorted(new.ImageLoaderImageIO.extensions()))
    f = [P.new('RGB', (4, 4), c) for c in ((255, 0, 0), (0, 255, 0), (0, 0, 255))]
    for fmt in ('gif', 'webp', 'png', 'tiff'):
        b = io.BytesIO(); f[0].save(b, fmt, save_all=True, append_images=f[1:], lossless=True)
        r = [len(m.ImageLoaderImageIO('m', ext=fmt, rawdata=io.BytesIO(b.getvalue()), inline=True)._data) for m in (old, new)]
        print(f'IOS {fmt}: {r[0]} of 3 images with the nightly, {r[1]} with the change')
    assert sys.platform == 'ios'
