#!/usr/bin/env python3
"""Writes decoder.py from layout.json.   python3 make_decoder.py [layout.json] [decoder.py]"""
import hashlib
import json
import sys

DROP = {'samples_one_change', 'samples', 'rows_checked', 'samples_checked', 'tests', 'not_kept', 'gaps', 'also_fits', 'fits_but_overlaps', 'note',
        'found_in', 'above_the_range', 'sample', 'rows', 'samples_compared', 'code_pages_that_fit'}


def slim(x):
    if isinstance(x, dict):
        return {k: slim(v) for k, v in x.items() if k not in DROP}
    if isinstance(x, list):
        return [slim(v) for v in x]
    return x


src = sys.argv[1] if len(sys.argv) > 1 else 'layout.json'
dst = sys.argv[2] if len(sys.argv) > 2 else 'decoder.py'
with open(src, 'rb') as f:
    raw = f.read()
y = json.loads(raw)
keep = {k: slim(y[k]) for k in ('file_size', 'lists', 'windows', 'constant', 'constant_bits', 'tab_before_numbers')}
text = json.dumps(keep, ensure_ascii=True, separators=(',', ':'))
lines = [text[i:i + 150] for i in range(0, len(text), 150)]
body = CODE = open(__file__.replace('make_decoder.py', 'decoder_template.py')).read()
out = body.replace('@@SHA@@', hashlib.sha256(raw).hexdigest()).replace("'@@LAYOUT@@'", '(\n' + '\n'.join('    ' + repr(t) for t in lines) + '\n)')
with open(dst, 'w') as f:
    f.write(out)
print('wrote', dst, len(out), 'bytes')
