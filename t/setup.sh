sw_vers | tr '\n' ' '; uname -m; xcodebuild -version | head -1
python -m venv n; n/bin/pip install -q "kivy[base]" cython setuptools pytest pytest-timeout --pre --extra-index-url https://kivy.org/downloads/simple/ 2>&1 | grep -v notice
S=$(n/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))'); echo "S=$S" >> "$GITHUB_ENV"
n/bin/python -c 'import kivy, PIL; from kivy import _version as v; print("R kivy", kivy.__version__, v._kivy_git_hash, v._kivy_build_date, "Pillow", PIL.__version__)' 2>/dev/null
cp -R py/* "$S/kivy/"; cp tests/* "$S/kivy/tests/"; tar xzf t/suite.tar.gz -C "$S/kivy/tests"
for v in v/*; do (cd $v; ../../n/bin/python setup.py -q build_ext --inplace > build.log 2>&1 || { echo "R BUILD FAILED $v"; tail -40 build.log; }) & done; wait
echo "R built: $(ls -d v/*/img_imageio*.so | wc -l) of $(ls -d v/* | wc -l)"; grep -n "warning" v/cfg/build.log | head -20
n/bin/python mkanim.py
