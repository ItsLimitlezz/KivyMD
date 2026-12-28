# use the loader built from our branch as Kivy's "imageio" provider
import os
os.environ.update(KIVY_NO_ARGS='1', KIVY_GL_BACKEND='mock', KIVY_LOG_MODE='PYTHON')
import kivy.core.image
import kivyimageio.img_imageio
from kivy.core.image import ImageLoader
assert ImageLoader.loaders_by_name['imageio'].__module__ == 'kivyimageio.img_imageio'


import sys
import pytest

NEW = kivyimageio.img_imageio.ImageLoaderImageIO
print('IOS the nightly loader was imported before the new one:', 'kivy.core.image.img_imageio' in sys.modules)


@pytest.fixture(autouse=True)
def new_loader():
    # the comparison with the nightly's loader must not leave that one behind
    if ImageLoader.loaders_by_name['imageio'] is not NEW:
        print('IOS the old loader was back')
    ImageLoader.loaders_by_name['imageio'] = NEW
    yield
