# use the loader built from our branch as Kivy's "imageio" provider
import os
os.environ.update(KIVY_NO_ARGS='1', KIVY_GL_BACKEND='mock', KIVY_LOG_MODE='PYTHON')
import kivy.core.image
import kivyimageio.img_imageio
from kivy.core.image import ImageLoader
assert ImageLoader.loaders_by_name['imageio'].__module__ == 'kivyimageio.img_imageio'
