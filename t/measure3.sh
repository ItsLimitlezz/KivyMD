use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
A() { n/bin/python -X faulthandler t/all.py "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-420; }
for v in new split; do use $v; A $v webps; A $v frames | grep webp; done
n/bin/python - <<'PY'
import json
for f in ('.json', '-webps.json'):
    a, b = (json.load(open(x + f)) for x in ('new', 'split')); c = {}
    for k in a:
        x, y = ([bytes.fromhex(i if isinstance(i, str) else i[2]) for i in q[k]] if not isinstance(q[k], str) else [] for q in (a, b))
        if len(x) != len(y): c['another number of frames'] = c.get('another number of frames', 0) + 1; continue
        for i, j in zip(x, y): d = max((abs(u - v) for u, v in zip(i, j)), default=0); d = '0' if not d else '1' if d == 1 else '2-3' if d < 4 else '4 or more'; c[d] = c.get(d, 0) + 1
    print('R split against new', f, 'largest difference per frame:', c)
PY
use split; A split real; A split bad | grep webp; A split gil | grep "webp.*ImageIO"; use new; A new real
