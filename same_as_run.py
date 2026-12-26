# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# same_as_run.py <new hashes.csv> <run/hashes.csv> <sample>: every .g77 of the sample must be in both lists, with the same hash.
import csv,re,sys
def pick(rows,sample): return {r['File']:r['SHA-256'].lower() for r in rows if re.fullmatch(re.escape(sample)+r'(-\d+)?\.g77',r['File'])}
def problems(new,old,sample):
    a,b=pick(new,sample),pick(old,sample)
    if not b: return [f'{sample}: not in the first run']
    return [f'{f}: '+('missing now' if f not in a else 'not in the first run' if f not in b else 'different hash') for f in sorted(a.keys()|b.keys()) if a.get(f)!=b.get(f)]
if __name__=='__main__':
    read=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
    new,old,sample=read(sys.argv[1]),read(sys.argv[2]),sys.argv[3]; bad=problems(new,old,sample)
    print('\n'.join(bad) or f'{sample}: all {len(pick(old,sample))} files are the same as in the first run'); sys.exit(bool(bad))
