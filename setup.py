# only Kivy's Mac/iOS image loader, built the way Kivy's setup.py does it for iOS
from setuptools import setup, Extension
from Cython.Build import cythonize
F = ['Foundation', 'CoreFoundation', 'CoreGraphics', 'ImageIO', 'Accelerate', 'UniformTypeIdentifiers', 'CoreServices']
setup(name='kivyimageio', version='1.0', packages=['kivyimageio'], package_dir={'': 'src'}, ext_modules=cythonize([Extension(
    'kivyimageio.img_imageio', ['src/kivyimageio/img_imageio.pyx'], extra_compile_args=['-ObjC++'],
    extra_link_args=[a for f in F for a in ('-framework', f)])], language_level=3))
