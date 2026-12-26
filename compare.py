import csv,sys
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
a,b=rd(sys.argv[1]),rd(sys.argv[2]); print(len(a),'in',len(b),'out')
from collections import Counter
ws=0; diffs=[]
for x,y in zip(a,b):
    for k in x:
        if x[k]!=y[k]:
            if x[k].strip()==y[k].strip(): ws+=1
            else: diffs.append((x['Channel Name'],k,x[k],y[k]))
print('whitespace-only differences:',ws)
c=Counter((k,i,o) for _,k,i,o in diffs)
for (k,i,o),n in c.most_common(): print(f"{n:3} x {k}: in {i!r} -> out {o!r}   e.g. {next(d[0] for d in diffs if d[1:]==(k,i,o))}")
