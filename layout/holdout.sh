#!/bin/sh
# Derives a layout without some samples and decodes those. holdout.sh NAME REGEX
set -e
export OPENBLAS_NUM_THREADS=1
mkdir -p run/$1
python3 analyse.py --jobs 2 --without "$2" --json run/$1/layout.json --md run/$1/layout.md >/dev/null 2>run/$1/log
python3 make_decoder.py run/$1/layout.json run/$1/decoder.py >/dev/null
DECODER_DIR=run/$1 python3 selftest.py /bundle "$2" > run/$1/selftest.txt
