#!/bin/bash
# Two plain runs and one with a random number of bytes in front, then the control, the decoder and the selftest.
# Stops at the first thing that fails; old results are removed first, so that they can't be taken for new ones.
cd "$(dirname "$0")" || exit 1
rm -f run/a.* run/b.* run/p.*
python3 analyse.py --jobs 2 --json run/a.json --md run/a.md --diffs run/a.csv >run/a.txt 2>run/a.log & A=$!
python3 analyse.py --jobs 1 --json run/b.json --md run/b.md >run/b.txt 2>run/b.log & B=$!
python3 analyse.py --jobs 1 --pad random --json run/p.json --md run/p.md >run/p.txt 2>run/p.log & P=$!
bad=0
for x in $A $B $P; do wait $x || bad=1; done
[ $bad = 0 ] || { echo "an analysis run failed"; tail -n 4 run/?.log; exit 1; }
for x in txt md json; do
    [ -s run/a.$x ] || { echo "run/a.$x is empty"; exit 1; }
done
cp run/a.json layout.json && cp run/a.md layout.md && mv run/a.csv diffs.csv || exit 1
{
    echo "control.py run/a.json run/b.json run/p.json"
    python3 control.py run/a.json run/b.json run/p.json
    for x in txt md json; do
        cmp run/a.$x run/b.$x && echo "$x of the two plain runs: equal ($(wc -c <run/a.$x) bytes)"
    done
    echo; echo "coverage.py"
    python3 coverage.py
} > control.txt 2>&1
cat control.txt
python3 make_decoder.py || exit 1
python3 selftest.py > selftest.txt || echo "selftest.py ended with code $?"
sed -n '1,5p' selftest.txt
