use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
A() { n/bin/python -X faulthandler t/all.py "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-420; }
for v in old new; do use $v; A $v frames; n/bin/python t/suite.py $v 2>&1 | grep "SUITE\|rror" | sed 's/^/R /'; A $v empty | head -4; done
n/bin/python - <<'PY'
import json
a, b = (json.load(open(x + '.json')) for x in ('old', 'new'))
one = [k for k in a if a[k] == b[k]]; more = [k for k in a if a[k] != b[k]]
print('R the same as before:', *one); print('R more frames, first one as before:', *[k for k in more if not isinstance(a[k], str) and a[k][0] == b[k][0]]); print('R other changes:', *[k for k in more if isinstance(a[k], str) or a[k][0] != b[k][0]])
PY
use new; A new hand; A new bad; A new speed; for v in gil new; do use $v; A $v gil; done
for v in old new; do use $v; A $v mem; done
