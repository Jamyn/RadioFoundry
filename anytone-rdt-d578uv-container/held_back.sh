#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# held_back.sh table <bundle of bundle_held_back.py> <new folder> [<readings A> <readings B> [<readings C>]]: makes the tables of expected values in the container. A folder with readings has reading-main.tsv, reading-second.tsv and reading-control.tsv.
# held_back.sh check <folder with the .rdt files> <folder of "table"> <new folder>: runs the decoder and the check on every build, once. It refuses if the SHA-256 of the tables isn't in the public branch. Both are for the third set of held-back samples (plan 3).
# The baseline that lies in every archive is an open sample, with the same SHA-256. It has no export here, isn't counted and isn't checked. TRY=1: for open samples, to try it. TRY=first: for the first set, which is open now; its samples are counted by its tables. TRY=rehearsal3: the same for the rehearsal; BUILDS names its builds. Exit code of both: 0 only if every build gave 0.
set -euo pipefail; umask 077; here=$(cd "$(dirname "$0")" && pwd); repo=$(dirname "$here"); P=anytone-rdt-d578uv; how=$1; one=$(realpath "$2"); KINDS='main second control'; [ -z "${TRY:-}" ] || KINDS=${BUILDS:-$KINDS}
lines(){ local t=held-back-3; case ${TRY:-} in '') ;; first) t=held-back;; rehearsal3) t=rehearsal3;; *) ls "$one/held-back/$1/exports" | wc -l; return;; esac; tail -n +2 "$repo/$P-hashes-$t-$1.tsv" | grep -vc "^baseline-"; }
case $how in
table) out=$3; [ ! -e "$out" ]; mkdir -p "$out/work"; n=0; more=''
  for r in "${@:4}"; do n=$((n+1)); mkdir "$out/work/readings-$n"; cp "$r"/reading-*.tsv "$out/work/readings-$n/"; done
  { echo 'cd /work; code=0'; for k in $KINDS; do more=''; [ $n -lt 2 ] || more="--reading readings-1/reading-$k.tsv --reading readings-2/reading-$k.tsv"; [ $n -lt 3 ] || more="$more --third readings-3/reading-$k.tsv"
    echo "python3 -I /bundle/$P-expect.py table /bundle/held-back/$k /work/$k --untouched /bundle/untouched.json --count $(lines $k) $more; c=\$?; echo \"$k: exit code \$c\"; [ \$c = 0 ] || code=1"; done; echo 'exit $code'; } > "$out/work/run.sh"
  "$here/box.sh" checker-expect "$one" "$out" bash /work/run.sh;;
check) table=$(realpath "$3"); out=$4; [ ! -e "$out" ]
  if [ -z "${TRY:-}" ]; then git -C "$repo" fetch -q origin "refs/heads/evidence/$P"; for k in $KINDS; do git -C "$repo" show "FETCH_HEAD:$P-expected.sha256" | grep -qx "$(sha256sum "$table/work/$k/expected.jsonl" | cut -c1-64)  3 $k"; done
    for f in layout.json decode.py check.py expect-letters.json; do git -C "$repo" show "refs/tags/$P-layout-frozen-3:$P-$f" | cmp - "$repo/$P-$f"; done; fi
  mkdir -p "$out/bundle"; for k in $KINDS; do mkdir "$out/bundle/$k"; cp "$table/work/$k/expected.jsonl" "$out/bundle/$k/"; cp -r "$one/$k/samples" "$out/bundle/$k/"; rm -f "$out/bundle/$k/samples"/baseline-*.rdt; done
  for f in layout.json decode.py check.py expect-letters.json; do cp "$repo/$P-$f" "$out/bundle/"; done; echo checker-run > "$out/bundle/ROLE"; (cd "$out/bundle" && find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | xargs -d '\n' sha256sum > /dev/shm/sums.$$ && mv /dev/shm/sums.$$ SHA256SUMS)
  mkdir -p "$out/work"; { echo 'cd /work; code=0'; for k in $KINDS; do echo "python3 -I /bundle/$P-check.py /bundle/$k/expected.jsonl /bundle/$k/samples /bundle/$P-layout.json /bundle/$P-decode.py /work/report-$k.txt /work/differences-$k.txt; c=\$?; echo \"$k: exit code \$c\"; [ \$c = 0 ] || code=1"; done; echo 'exit $code'; } > "$out/work/run.sh"
  "$here/box.sh" checker-run "$out/bundle" "$out" bash /work/run.sh;;
*) echo "unknown: $how"; exit 2;; esac
