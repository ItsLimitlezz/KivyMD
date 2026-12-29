use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
P="$PWD/n/bin/python"
A() { "$P" -X faulthandler "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-900; }
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
for v in new one lim $(cd v; ls -d l[0-9]*); do
  use $v; T kivy/tests/test_image.py -k "TestImageIOFrames or AnimatedWebp" -rfE
  echo "R $v: $(grep -o -m1 "Fatal.*" out.txt) $(tail -n 2 out.txt | tr '\n' ' ') $(grep -o "TestImageIOFrames::.* - " out.txt | sed 's/TestImageIOFrames:://; s/ - //' | tr '\n' ' ')"
done
use lim; for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfE; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'; done
A t/big.py make gif 1920 1080 300; A t/big.py make gif 1920 1080 64; A t/big.py make gif 1920 1080 65; A t/big.py make webp 1920 1080 64; A t/big.py make webp 1920 1080 150
use new; A t/big.py new gif 1920 1080 300
use one; A t/big.py one webp 1920 1080 150
use lim; for a in "gif 1920 1080 300" "gif 1920 1080 65" "gif 1920 1080 64" "webp 1920 1080 150" "webp 1920 1080 64"; do A t/big.py lim $a; done
for v in one lim; do use $v; A t/bad.py $v; done; A t/bad.py compare one lim
for v in one lim; do use $v; A t/all.py $v webps > /dev/null; A t/all.py $v frames > /dev/null; done
"$P" - <<'PY'
import json
for f in ('.json', '-webps.json'):
    a, b = (json.load(open(x + f)) for x in ('one', 'lim')); print('R lim against one', f, len(a), 'files,', sum(a[k] == b[k] for k in a), 'the same')
PY
for v in lim; do use $v; A t/all.py $v real; done
