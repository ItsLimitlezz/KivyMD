# The .spec file from KivyMD's docs. kivy_deps only exists on Windows.
import os
import sys

if sys.platform == "win32":
    from kivy_deps import angle, glew, sdl2

    trees = [Tree(p) for p in (sdl2.dep_bins + glew.dep_bins + angle.dep_bins)]
else:
    trees = []

from kivymd import hooks_path as kivymd_hooks_path

path = os.path.abspath(".")

a = Analysis(
    ["main.py"],
    pathex=[path],
    hookspath=[kivymd_hooks_path],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    *trees,
    debug=False,
    strip=False,
    upx=False,
    name="app_name",
    console=True,
)
