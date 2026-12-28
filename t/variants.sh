# every version against the new tests; the new version also against the whole test files
use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
P="$PWD/n/bin/python"
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
for v in new gil m1-first-only m2-any-format m3-no-gif m4-no-webp m5-no-check m6-empty m7-index old; do
  use $v; T kivy/tests/test_image.py -k "(TestImageIOFrames or AnimatedWebp) and not empty" -rfE
  echo "R $v: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'
  T kivy/tests/test_image.py -k "TestImageIOFrames and empty"
  echo "R $v, empty files: $(grep -m1 "Fatal\|Segm" out.txt) $(tail -n 2 out.txt | tr '\n' ' ')"
done
use new; for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfEs; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR\|^SKIPPED" out.txt | cut -c1-190 | sed 's/^/R    /'; done
