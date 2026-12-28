# the checks of the Mac trial, in the simulator
import json, os, runpy, shutil, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__))

def run(name, *args):
    argv = sys.argv; sys.argv = [name, *args]
    try: runpy.run_path(os.path.join(HERE, name))
    finally: sys.argv = argv

@pytest.fixture(scope='session')
def pics(tmp_path_factory):
    d = tmp_path_factory.mktemp('x'); os.chdir(d); run('mkanim.py'); os.chdir(d)
    for f in os.listdir(HERE):
        if f.endswith('.gif'): shutil.copy(os.path.join(HERE, f), d)
    return d

@pytest.mark.parametrize('what', ['frames', 'hand', 'bad', 'speed', 'gil', 'mem', 'threads', 'real', 'empty'])
def test_checks(what, pics, monkeypatch):
    os.chdir(pics); print()
    monkeypatch.setenv('LOADER', 'kivyimageio.img_imageio'); run('all_checks.py', 'new', what)
    if what == 'frames':
        monkeypatch.setenv('LOADER', 'kivy.core.image.img_imageio'); run('all_checks.py', 'old', what)
        a, b = (json.load(open(x + '.json')) for x in ('old', 'new'))
        print('R the same as with the nightly:', *[k for k in a if a[k] == b[k]]); print('R more frames, first one as before:', *[k for k in a if a[k] != b[k] and not isinstance(a[k], str) and a[k][0] == b[k][0]]); print('R other changes:', *[k for k in a if a[k] != b[k] and (isinstance(a[k], str) or a[k][0] != b[k][0])])
