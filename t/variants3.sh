use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
P="$PWD/n/bin/python"
A() { "$P" -X faulthandler "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-420; }
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
for v in webp new w1-no-profile w2-never-blend w3-always-blend w4-no-clear w5-no-bounds w6-no-place w7-no-alpha-flag w8-no-padding w9-incomplete; do
  use $v; T kivy/tests/test_image.py -k "TestImageIOFrames or AnimatedWebp" -rfE
  echo "R $v: $(grep -o -m1 "Fatal.*" out.txt) $(tail -n 2 out.txt | tr '\n' ' ') $(grep -o "TestImageIOFrames::.* - " out.txt | sed 's/TestImageIOFrames:://; s/ - //' | tr '\n' ' ')"
done
use webp; for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfE; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'; done
for v in new webp w9-incomplete; do use $v; A t/extra.py $v; done
for v in new webp; do use $v; A t/all.py $v webps; A t/all.py $v frames | grep webp; A t/all.py $v bad | grep webp; done
"$P" - <<'PY'
import json
for f in ('.json', '-webps.json'):
    a, b = (json.load(open(x + f)) for x in ('new', 'webp')); c = {}
    for k in a:
        x, y = ([bytes.fromhex(i if isinstance(i, str) else i[2]) for i in q[k]] if not isinstance(q[k], str) else [] for q in (a, b))
        if len(x) != len(y): c['another number of frames'] = c.get('another number of frames', 0) + 1; continue
        for i, j in zip(x, y): d = max((abs(u - v) for u, v in zip(i, j)), default=0); d = '0' if not d else '1' if d == 1 else '2-3' if d < 4 else '4 or more'; c[d] = c.get(d, 0) + 1
    print('R webp against new', f, 'largest difference per frame:', c)
PY
use webp; A t/all.py webp real; A t/all.py webp gil | grep "webp"; A t/all.py webp mem | grep "webp"; A t/all.py webp threads
