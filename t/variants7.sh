P="$PWD/n/bin/python"; rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/lazy/img_imageio*.so "$S/kivy/core/image/"
A() { "$P" -X faulthandler "$@" 2>&1 | grep -v "^\[\(INFO\|DEBUG\|WARNING\)\|^\s*$" | cut -c1-900; }
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfE; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'; done
for e in gif webp; do for n in 32 100; do A t/big.py make $e 1920 1080 $n; done; done
for e in gif webp; do for l in 0 256; do KCFG_IMAGE_MAX_ANIMATION_SIZE=$l A t/play.py big $e 100 $l; done; KCFG_IMAGE_MAX_ANIMATION_SIZE=256 A t/play.py big $e 32 256; done
A t/play.py same; A t/play.py hurt; A t/play.py leak
