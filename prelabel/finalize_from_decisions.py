# -*- coding: utf-8 -*-
"""Finalize after human review. Fill human_decision=accept in review_candidates_tiered.csv.
Outputs source-level and tile-level labels for prelabel tiles (existing + accepted candidates)."""
import csv, re
from pathlib import Path
ROOT=Path(r'D:\data1\data'); D=Path(r'D:\deepseek\prelabel_work\deliverable')
OUT=Path(r'D:\deepseek\prelabel_work\final_labels'); (OUT/'sources').mkdir(parents=True,exist_ok=True); (OUT/'tiles').mkdir(parents=True,exist_ok=True)
rows=list(csv.DictReader((D/'review_candidates_tiered.csv').open(encoding='utf-8-sig')))
accepted={}
for r in rows:
    if (r.get('human_decision') or '').strip().lower()=='accept': accepted.setdefault(r['source'],[]).append(r)
# source sizes from manifest? load source candidate JSON or image
from PIL import Image
tile_rows=list(csv.DictReader(open(r'D:\deepseek\prelabel_work\prelabel_manifest.csv',encoding='utf-8-sig')))
by_src_tiles={}
for r in tile_rows: by_src_tiles.setdefault(r['source'],[]).append(r['tile'])
tile_re=re.compile(r'^(.*)_(\d+)_(\d+)_(\d+)_(\d+)$')
for src,rs in sorted(accepted.items()):
    im=Image.open(ROOT/'allbig_yolo'/'images'/(src+'.JPG')); W,H=im.size
    p=ROOT/'allbig_yolo'/'labels'/(src+'.txt')
    lines=[l for l in p.read_text(encoding='utf-8',errors='ignore').splitlines() if l.strip()] if p.exists() else []
    for r in rs:
        x1,y1,x2,y2=map(float,[r['x1'],r['y1'],r['x2'],r['y2']])
        cx=(x1+x2)/2/W; cy=(y1+y2)/2/H; w=(x2-x1)/W; h=(y2-y1)/H
        if w>0 and h>0: lines.append(f'0 {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}')
    (OUT/'sources'/(src+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for tile in by_src_tiles.get(src,[]):
        m=tile_re.match(tile)
        if not m: continue
        x1,y1,x2,y2=map(int,m.groups()[1:]); tw=x2-x1; th=y2-y1
        tl=[]
        for line in lines:
            q=line.split()
            if len(q)!=5: continue
            cx,cy,bw,bh=map(float,q[1:]); fx=cx*W; fy=cy*H; fw=bw*W; fh=bh*H
            if not (x1<=fx<x2 and y1<=fy<y2): continue
            lx1=max(0,fx-fw/2-x1); ly1=max(0,fy-fh/2-y1); lx2=min(tw,fx+fw/2-x1); ly2=min(th,fy+fh/2-y1)
            if lx2-lx1<2 or ly2-ly1<2: continue
            tl.append(f'0 {(lx1+lx2)/2/tw:.6f} {(ly1+ly2)/2/th:.6f} {(lx2-lx1)/tw:.6f} {(ly2-ly1)/th:.6f}')
        (OUT/'tiles'/(tile+'.txt')).write_text('\n'.join(tl)+'\n',encoding='utf-8')
print('accepted sources',len(accepted),'accepted candidates',sum(len(v) for v in accepted.values()))
