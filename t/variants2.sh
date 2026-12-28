use() { rm -f "$S"/kivy/core/image/img_imageio*.so; cp v/$1/img_imageio*.so "$S/kivy/core/image/"; }
P="$PWD/n/bin/python"
T() { (cd "$S"; "$P" -X faulthandler -m pytest -q -p no:cacheprovider -o addopts= --timeout 100 "$@" > "$OLDPWD/out.txt" 2>&1; echo "exit code $?" >> "$OLDPWD/out.txt"); }
for v in new split m1-first-only m2-any-format m3-no-gif m4-no-webp m5-no-check m6-empty m7-index m8-no-data old; do
  use $v; T kivy/tests/test_image.py -k "(TestImageIOFrames or AnimatedWebp) and not empty" -rfE
  echo "R $v: $(tail -n 2 out.txt | tr '\n' ' ') $(grep -o "TestImageIOFrames::.* - " out.txt | sed 's/TestImageIOFrames:://; s/ - //' | tr '\n' ' ')"
  T kivy/tests/test_image.py -k "TestImageIOFrames and empty"; echo "R $v, empty files: $(grep -o -m1 "Fatal.*" out.txt) $(tail -n 1 out.txt)"
done
use new; for f in test_image.py test_image_provider.py test_imageloader.py; do T kivy/tests/$f -rfE; echo "R whole $f: $(tail -n 2 out.txt | tr '\n' ' ')"; grep "^FAILED\|^ERROR" out.txt | cut -c1-190 | sed 's/^/R    /'; done
use new; echo "R $(cd "$S"; "$P" "$OLDPWD/t/all.py" new hurt 2>/dev/null | grep "^R" | cut -c1-400)"
