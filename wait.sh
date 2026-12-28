#!/bin/sh
# wait.sh <run id> <seconds> <pattern>: waits for a run in our KivyMD fork, stores the log of each job, prints the matching lines
sh /mnt/development/MakemeRich/.tmp/paid/kivymd/t/ci.sh ItsLimitlezz/KivyMD $1 $2; mkdir -p logs/$1
for j in $(gh api "repos/ItsLimitlezz/KivyMD/actions/runs/$1/jobs?per_page=60" --jq '.jobs[].id'); do gh api repos/ItsLimitlezz/KivyMD/actions/jobs/$j/logs > logs/$1/$j.txt; echo "== $j $(grep -a -m1 -o "Image: macos-[0-9a-z-]*" logs/$1/$j.txt)"; grep -a -E "$3" logs/$1/$j.txt | sed 's/^[0-9TZ:.-]* //' | cut -c1-420; done
