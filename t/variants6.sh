use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
P="$PWD/n/bin/python"
A() { "$P" -X faulthandler "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-900; }
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
"$P" -c "from kivy.config import Config as C; print('R config', C.get('kivy', 'config_version'), dict(C['image']))" 2>/dev/null
for v in cfg $(cd v; ls -d c[0-9]*); do
  use $v; T kivy/tests/test_image.py -k "TestImageIOFrames or AnimatedWebp" -rfE
  echo "R $v: $(grep -o -m1 "Fatal.*" out.txt) $(tail -n 2 out.txt | tr '\n' ' ') $(grep -o "TestImageIOFrames::.* - " out.txt | sed 's/TestImageIOFrames:://; s/ - //' | tr '\n' ' ')"
done
use cfg; for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfE; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'; done
for e in gif webp; do for n in 32 33 64; do A t/big.py make $e 1920 1080 $n; done; done
for a in "gif 1920 1080 32" "gif 1920 1080 33" "webp 1920 1080 32" "webp 1920 1080 33"; do A t/big.py cfg $a; done
export KCFG_IMAGE_MAX_ANIMATION_SIZE=0; for a in "gif 1920 1080 64" "webp 1920 1080 64"; do A t/big.py no-limit $a; done
export KCFG_IMAGE_MAX_ANIMATION_SIZE=100; for a in "gif 1920 1080 32" "webp 1920 1080 32"; do A t/big.py limit-100 $a; done
unset KCFG_IMAGE_MAX_ANIMATION_SIZE; for w in real; do A t/all.py cfg $w; done
