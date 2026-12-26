# -*- coding: utf-8 -*-
from pathlib import Path
from collections import Counter
import csv
D=Path(r'D:\deepseek\prelabel_work\final_high')
# validate tiles
for sub in ['sources','tiles']:
    files=list((D/sub).glob('*.txt')); bad=0; boxes=0; empty=0; cls=Counter()
    for p in files:
        t=p.read_text(encoding='utf-8',errors='ignore').strip()
        if not t: empty+=1; continue
        for line in t.splitlines():
            q=line.split()
            if len(q)!=5: bad+=1; continue
            cls[q[0]]+=1
            vals=list(map(float,q[1:]))
            if any(v<0 or v>1 for v in vals): bad+=1
            boxes+=1
    print(sub,'files',len(files),'empty',empty,'boxes',boxes,'bad',bad,'classes',dict(cls))
# split overlap
sp={}
for s in ['train','val','test']:
    names=[l.strip() for l in (Path(r'D:\deepseek\prelabel_work\deliverable\final_split')/(s+'.txt')).read_text(encoding='utf-8').splitlines() if l.strip()]
    sp[s]=set('_'.join(n.split('_')[:2]) for n in names)
print('split overlap',len(sp['train']&sp['val']),len(sp['train']&sp['test']),len(sp['val']&sp['test']))
