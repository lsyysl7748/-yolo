# -*- coding: utf-8 -*-
"""Build tiered prelabel package from merged source candidates.
Tiers: high conf>=0.4, medium 0.2-0.4, low <0.2; only status=new candidates are added.
Existing official labels are kept. A candidate-level decisions CSV is written for human review.
"""
import json, csv, re
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(r'D:\data1\data')
REV=Path(r'D:\deepseek\prelabel_work\review_package')
OUT=Path(r'D:\deepseek\prelabel_work\deliverable'); OUT.mkdir(parents=True,exist_ok=True)
for d in ['labels_high_sources','labels_medium_sources','tiles_high','tiles_medium','overlays_high']:
    (OUT/d).mkdir(parents=True,exist_ok=True)
# load candidate table
rows=list(csv.DictReader((REV/'review_candidates.csv').open(encoding='utf-8-sig')))
for r in rows:
    c=float(r['conf'])
    r['tier']='high' if c>=0.4 else ('medium' if c>=0.2 else 'low')
    r['review_priority']='high' if (r['status']=='new' and r['tier']=='high') else ('medium' if (r['status']=='new' and r['tier']=='medium') else 'none')
# write tiered csv
fields=list(rows[0].keys()) if rows else ['candidate_id']
with (OUT/'review_candidates_tiered.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
# by source
by_src={}
for r in rows: by_src.setdefault(r['source'],[]).append(r)
# source split map
split_of={}
for r in csv.DictReader((Path(r'D:\deepseek\prelabel_work\prelabel_manifest.csv')).open(encoding='utf-8-sig')):
    split_of[r['source']]=r['split']
tile_manifest=list(csv.DictReader((Path(r'D:\deepseek\prelabel_work\prelabel_manifest.csv')).open(encoding='utf-8-sig')))
by_src_tiles={}
for r in tile_manifest: by_src_tiles.setdefault(r['source'],[]).append(r['tile'])
tile_re=re.compile(r'^(.*)_(\d+)_(\d+)_(\d+)_(\d+)$')
summary=[]
for src,rs in sorted(by_src.items()):
    j=json.loads((REV/'source_candidates'/f'{src}.json').read_text(encoding='utf-8'))
    W,H=j['image_size']
    existing=[]
    p=ROOT/'allbig_yolo'/'labels'/f'{src}.txt'
    if p.exists(): existing=[l for l in p.read_text(encoding='utf-8',errors='ignore').splitlines() if l.strip()]
    # source labels by tier
    for tier,name in [('high','labels_high_sources'),('medium','labels_medium_sources')]:
        lines=existing[:]
        for r in rs:
            if r['status']!='new': continue
            if tier=='high' and r['tier']!='high': continue
            if tier=='medium' and r['tier'] not in ('high','medium'): continue
            x1,y1,x2,y2=map(float,[r['x1'],r['y1'],r['x2'],r['y2']])
            cx=(x1+x2)/2/W; cy=(y1+y2)/2/H; w=(x2-x1)/W; h=(y2-y1)/H
            if w>0 and h>0: lines.append(f'0 {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}')
        (OUT/name/f'{src}.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
        # assign to prelabel tiles
        for tile in by_src_tiles.get(src,[]):
            m=tile_re.match(tile)
            if not m: continue
            x1,y1,x2,y2=map(int,m.groups()[1:]); tw=x2-x1; th=y2-y1
            tl=[]
            for line in lines:
                q=line.split()
                if len(q)!=5: continue
                cx,cy,bw,bh=map(float,q[1:])
                fx=cx*W; fy=cy*H; fw=bw*W; fh=bh*H
                # candidate center inside tile
                if not (x1<=fx<x2 and y1<=fy<y2): continue
                lx1=fx-fw/2-x1; ly1=fy-fh/2-y1; lx2=fx+fw/2-x1; ly2=fy+fh/2-y1
                lx1=max(0,lx1); ly1=max(0,ly1); lx2=min(tw,lx2); ly2=min(th,ly2)
                if lx2-lx1<2 or ly2-ly1<2: continue
                tl.append(f'0 {(lx1+lx2)/2/tw:.6f} {(ly1+ly2)/2/th:.6f} {(lx2-lx1)/tw:.6f} {(ly2-ly1)/th:.6f}')
            sub='tiles_high' if tier=='high' else 'tiles_medium'
            (OUT/sub/f'{tile}.txt').write_text('\n'.join(tl)+'\n',encoding='utf-8')
    summary.append({'split':split_of.get(src,'?'),'source':src,'existing':len(existing),
                    'high_new':sum(r['status']=='new' and r['tier']=='high' for r in rs),
                    'medium_new':sum(r['status']=='new' and r['tier']=='medium' for r in rs),
                    'low_new':sum(r['status']=='new' and r['tier']=='low' for r in rs)})
with (OUT/'summary_by_source.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['split','source','existing','high_new','medium_new','low_new']); w.writeheader(); w.writerows(summary)
print('done sources',len(summary),'high',sum(r['high_new'] for r in summary),'medium',sum(r['medium_new'] for r in summary),'low',sum(r['low_new'] for r in summary))
