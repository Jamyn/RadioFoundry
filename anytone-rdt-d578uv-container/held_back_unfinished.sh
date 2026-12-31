#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# The same as held_back.sh, but "look" and "check" go on although pictures still have to be read (--unfinished; section 28 of the departures): the check can't pass then.
# held_back.sh table <bundle of bundle_held_back.py> <new folder> [<second reading> ...] [third=<third look>]: makes the tables of expected values in the container. A folder with readings has reading-main.tsv, reading-second.tsv and reading-control.tsv. Without one the script's reading is the only one:
#   then the table isn't finished, and work/<build>/read-by-the-script-only.tsv is the form for the second reader. work/<build>/to-read.tsv is the one for the third look.
# held_back.sh read <bundle of bundle_readings.py with the second reader's program and the forms main, second, control> <new folder>: runs that program on every form; work/ is then a folder with readings.
# held_back.sh look <the same as for check>: looks at files and tables as the check does before it starts. No decoder runs, and nothing has to be public.
# held_back.sh check <folder with the .rdt files> <folder of "table"> <new folder>: runs the decoder and the check on every build, once. It refuses if the SHA-256 of the tables isn't in the public branch. Both are for the third set of held-back samples (plan 3).
# The baseline that lies in every archive is an open sample, with the same SHA-256. It has no export here, isn't counted and isn't checked. TRY=1: for open samples, to try it. TRY=first: for the first set, which is open now; its samples are counted by its tables, and they were made before the third plan (--older). TRY=rehearsal3: the same for the rehearsal; BUILDS names its builds. Exit code of both: 0 only if every build gave 0.
set -euo pipefail; umask 077; here=$(cd "$(dirname "$0")" && pwd); repo=$(dirname "$here"); P=anytone-rdt-d578uv; how=$1; one=$(realpath "$2"); KINDS='main second control'; [ -z "${TRY:-}" ] || KINDS=${BUILDS:-$KINDS}
older=''; [ "${TRY:-}" != first ] || older=--older
lines(){ local t=held-back-3; case ${TRY:-} in '') ;; first) t=held-back;; rehearsal3) t=rehearsal3;; *) ls "$one/held-back/$1/exports" | wc -l; return;; esac; tail -n +2 "$repo/$P-hashes-$t-$1.tsv" | grep -vc "^baseline-"; }
case $how in
table) out=$3; [ ! -e "$out" ]; mkdir -p "$out/work"; n=0; third=''; more="$older"
  for r in "${@:4}"; do n=$((n+1)); how2=--reading; case $r in third=*) how2=--third; r=${r#third=};; esac; mkdir "$out/work/readings-$n"
    for k in $KINDS; do [ -s "$r/reading-$k.tsv" ] || { echo "no reading of $k in $r"; exit 2; }; cp "$r/reading-$k.tsv" "$out/work/readings-$n/"; done; more="$more $how2 readings-$n/reading-KIND.tsv"; done
  { echo 'cd /work; code=0'; for k in $KINDS; do
    echo "python3 -I /bundle/$P-expect.py table /bundle/held-back/$k /work/$k --untouched /bundle/untouched.json --build $k --count $(lines $k) ${more//KIND/$k}; c=\$?; echo \"$k: exit code \$c\"; [ \$c = 0 ] || code=1"; done; echo 'exit $code'; } > "$out/work/run.sh"
  "$here/box.sh" checker-expect "$one" "$out" bash /work/run.sh;;
read) out=$3; [ ! -e "$out" ]; mkdir -p "$out/work"; { echo 'cd /work; code=0'; for k in $KINDS; do echo "python3 -I /bundle/$P-read.py /bundle/$k/form.tsv /bundle/$k/pictures /work/reading-$k.tsv; c=\$?; echo \"$k: exit code \$c\"; [ \$c = 0 ] || code=1"; done; echo 'exit $code'; } > "$out/work/run.sh"
  "$here/box.sh" checker-reading "$one" "$out" bash /work/run.sh;;
look|check) look=''; [ "$how" = check ] || look=--look; table=$(realpath "$3"); out=$4; [ ! -e "$out" ]
  if [ -z "${TRY:-}$look" ]; then git -C "$repo" fetch -q origin "refs/heads/evidence/$P"; for k in $KINDS; do git -C "$repo" show "FETCH_HEAD:$P-expected.sha256" | grep -qx "$(sha256sum "$table/work/$k/expected.jsonl" | cut -c1-64)  3 $k"; done
    for f in layout.json decode.py check.py expect-letters.json; do git -C "$repo" show "refs/tags/$P-layout-frozen-3:$P-$f" | cmp - "$repo/$P-$f"; done; fi
  mkdir -p "$out/bundle"; for k in $KINDS; do mkdir "$out/bundle/$k"; cp "$table/work/$k/expected.jsonl" "$out/bundle/$k/"; cp -r "$one/$k/samples" "$out/bundle/$k/"; rm -f "$out/bundle/$k/samples"/baseline-*.rdt; done
  for f in layout.json decode.py check.py expect-letters.json; do cp "$repo/$P-$f" "$out/bundle/"; done; echo checker-run > "$out/bundle/ROLE"; (cd "$out/bundle" && find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | xargs -d '\n' sha256sum > /dev/shm/sums.$$ && mv /dev/shm/sums.$$ SHA256SUMS)
  mkdir -p "$out/work"; { echo 'cd /work; code=0'; for k in $KINDS; do echo "python3 -I /bundle/$P-check.py --unfinished $look $older /bundle/$k/expected.jsonl /bundle/$k/samples /bundle/$P-layout.json /bundle/$P-decode.py /work/report-$k.txt /work/differences-$k.txt; c=\$?; echo \"$k: exit code \$c\"; [ \$c = 0 ] || code=1"; done; echo 'exit $code'; } > "$out/work/run.sh"
  "$here/box.sh" checker-run "$out/bundle" "$out" bash /work/run.sh;;
*) echo "unknown: $how"; exit 2;; esac
