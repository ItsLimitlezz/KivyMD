use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
A() { n/bin/python -X faulthandler t/all.py "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-420; }
for v in old new; do use $v; A $v hurt; A $v frames > /dev/null; done
n/bin/python - <<'PY'
import json
a, b = (json.load(open(x + '-hurt.json')) for x in ('old', 'new'))
for k in a:
    c = {}
    for x, y in zip(a[k], b[k]): w = 'the same' if x == y else f'{x if x == "blank" or "rror" in x or "xcept" in x else "picture"} -> {y if y == "blank" or "rror" in y else "picture"}'; c[w] = c.get(w, 0) + 1
    print('R damaged', k, c)
PY
use split; A split frames | grep webp; n/bin/python - <<'PY'
import json
a, b = (json.load(open(x + '.json')) for x in ('new', 'split'))
print('R split gives other frames for:', *[k for k in a if a[k] != b[k]])
for k in a:
    if a[k] != b[k] and not isinstance(b[k], str): print('R   ', k, len(a[k]), len(b[k]), 'largest difference', max(abs(i - j) for x, y in zip(a[k], b[k]) for i, j in zip(bytes.fromhex(x[2]), bytes.fromhex(y[2]))))
PY
for v in new split; do use $v; A $v real; done; use split; A split bad | grep webp
use gil; A gil gil; use new; A new gil; A new threads
