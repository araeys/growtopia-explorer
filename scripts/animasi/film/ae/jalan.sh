#!/bin/bash
# jalan.sh file.jsx [seconds]: gives a script to the listening After Effects (starts it when needed) and waits until it is done
cd "$(dirname "$0")"; mkdir -p uji; AFX="${AFX:-/c/Program Files/Adobe/Adobe After Effects 2026/Support Files/AfterFX.exe}"
if ! tasklist | grep -qi afterfx.exe; then rm -f uji/server.log; D="$(cygpath -m "$PWD")/"; printf '$.global.AEDIR="%s"; $.evalFile(new File("%sserver.jsx"));\n' "$D" "$D" > uji/mulai.jsx; ("$AFX" -r "$(cygpath -w "$PWD/uji/mulai.jsx")" >/dev/null 2>&1 &); for i in $(seq 1 60); do sleep 1; grep -q siap uji/server.log 2>/dev/null && break; done; fi
: > uji/server.log; cygpath -m "$PWD/$1" > uji/job.tmp; mv uji/job.tmp uji/job.txt
for i in $(seq 1 $((${2:-50}*2))); do sleep .5; grep -q "_JOB" uji/server.log && break; done; cat uji/server.log
