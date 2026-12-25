# packages the button app with the .spec file from the docs, starts it and taps the button. usage: run.sh <app>
mkdir -p out/$1 && cp .github/try/$1.py out/$1/main.py && cp .github/try/main.spec out/$1/ && cd out/$1
python -c "import kivymd; print('KivyMD', kivymd.__version__)" 2>/dev/null | tail -n 1
echo "== $1, not packed"; python main.py > plain.txt 2>&1; echo "exit $?"; grep -a "TAP WORKED" plain.txt || tail -n 5 plain.txt
python -m PyInstaller --noconfirm --log-level WARN main.spec > build.txt 2>&1; echo "== $1, packed (build exit $?)"
ls dist; ./dist/app_name* > run.txt 2>&1; echo "exit $?"; grep -avE "\[(INFO|DEBUG) *\]" run.txt | tail -n 14
if grep -aq "TAP WORKED" run.txt; then echo "RESULT $1: works"; else echo "RESULT $1: broken: $(grep -aE '(Error|Exception|Unable to import)' run.txt | tail -n 1)"; fi
