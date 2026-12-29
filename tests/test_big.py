# one large animation in the simulator: the limit with its real value
import io, time
import pytest


@pytest.mark.parametrize('ext', ['gif', 'webp'])
@pytest.mark.parametrize('count', [64, 65])
def test_big(ext, count, monkeypatch, tmp_path):
    from PIL import Image as P
    from kivy.core.image import ImageLoader
    from kivyimageio import img_imageio
    said = []; monkeypatch.setattr(img_imageio.Logger, 'warning', said.append)
    base = P.radial_gradient('L').resize((1920, 1080)); f = []
    for i in range(count):
        im = base.copy(); im.paste(i, (i * 9, i * 5, i * 9 + 40, i * 5 + 40)); f.append(im if ext == 'gif' else im.convert('RGB'))
    fn = str(tmp_path / ('big.' + ext)); f[0].save(fn, ext, save_all=True, append_images=f[1:], **({} if ext == 'gif' else dict(method=0)))
    t = time.time(); im = ImageLoader.loaders_by_name['imageio'](fn, keep_data=True); t = time.time() - t
    print(f'\nIOS big {ext}: {len(im._data)} of {count} frames of 1920x1080 in {t:.2f} s, warnings: {said}')
    assert len(im._data) == (count if count == 64 else 1)
