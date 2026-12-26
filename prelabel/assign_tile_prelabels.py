# -*- coding: utf-8 -*-
import json, re, csv
from pathlib import Path
ROOT=Path(r'D:\data1\data')
REV=Path(r'D:\deepseek\prelabel_work\review_package')
MAN=Path(r'D:\deepseek\prelabel_work\prelabel_manifest.csv')
OUT=REV/'tile_prelabels'; OUT.mkdir(parents=True,exist_ok=True)
rows=list(csv.DictReader(MAN.open(encoding='utf-8-sig')))
by_src={}
for r in rows: by_src.setdefault(r['source'],[]).append(r)
tile_re=re.compile(r'^(.*)_(\d+)_(\d+)_(\d+)_(\d+)$')
for src,rs in sorted(by_src.items()):
    cand_path=REV/'source_candidates'/f'{src}.json'
    if not cand_path.exists(): continue
    data=json.loads(cand_path.read_text(encoding='utf-8'))
    cands=data['candidates']
    for r in rs:
        stem=r['tile']; m=tile_re.match(stem)
        if not m: continue
        x1,y1,x2,y2=map(int,m.groups()[1:]); tw=x2-x1; th=y2-y1
        lines=[]
        for c in cands:
            bx=c['xyxy']; cx=(bx[0]+bx[2])/2; cy=(bx[1]+bx[3])/2
            if not (x1<=cx<x2 and y1<=cy<y2): continue
            lx1=max(0,bx[0]-x1); ly1=max(0,bx[1]-y1); lx2=min(tw,bx[2]-x1); ly2=min(th,bx[3]-y1)
            if lx2-lx1<2 or ly2-ly1<2: continue
            lines.append(f"0 {(lx1+lx2)/2/tw:.6f} {(ly1+ly2)/2/th:.6f} {(lx2-lx1)/tw:.6f} {(ly2-ly1)/th:.6f}")
        (OUT/f'{stem}.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('tiles written',len(list(OUT.glob('*.txt'))))
