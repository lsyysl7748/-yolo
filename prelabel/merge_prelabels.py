# -*- coding: utf-8 -*-
"""Merge tile-level prelabel predictions back to source coordinates, compare with existing labels, write review package."""
import json, re, csv
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

ROOT = Path(r"D:\data1\data")
PREDS = Path(r"D:\deepseek\prelabel_work\preds_tiles.json")
OUT = Path(r"D:\deepseek\prelabel_work\review_package")
MANIFEST = Path(r"D:\deepseek\prelabel_work\prelabel_manifest.csv")
OUT.mkdir(parents=True, exist_ok=True)
(OUT/"source_candidates").mkdir(exist_ok=True)
(OUT/"source_merged_labels").mkdir(exist_ok=True)
(OUT/"tile_prelabels").mkdir(exist_ok=True)
(OUT/"overlays").mkdir(exist_ok=True)

preds = json.loads(PREDS.read_text(encoding="utf-8"))
rows = list(csv.DictReader(MANIFEST.open(encoding="utf-8-sig")))
split_of = {}
for r in rows: split_of[r["source"]] = r["split"]

tile_re = re.compile(r"^(.*)_(\d+)_(\d+)_(\d+)_(\d+)$")
def iou(a,b):
    x1=max(a[0],b[0]); y1=max(a[1],b[1]); x2=min(a[2],b[2]); y2=min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1)
    ua=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/ua if ua>0 else 0

def nms(boxes, thr=0.45):
    out=[]
    for b in sorted(boxes, key=lambda z:z['conf'], reverse=True):
        if all(iou(b['xyxy'],o['xyxy'])<thr for o in out): out.append(b)
    return out

# read source-level existing labels in pixel coords
def read_existing(src):
    p=ROOT/'allbig_yolo'/'labels'/f'{src}.txt'
    im=Image.open(ROOT/'allbig_yolo'/'images'/f'{src}.JPG')
    W,H=im.size
    res=[]
    if p.exists():
        for line in p.read_text(encoding='utf-8',errors='ignore').splitlines():
            q=line.split()
            if len(q)!=5: continue
            x,y,w,h=map(float,q[1:])
            res.append([(x-w/2)*W,(y-h/2)*H,(x+w/2)*W,(y+h/2)*H])
    return res,W,H

by_src={}
for stem,rec in preds.items():
    m=tile_re.match(stem)
    if not m: continue
    src=m.group(1); x1,y1,x2,y2=map(int,m.groups()[1:])
    for b in rec['boxes']:
        bx=b['xyxy']
        # map tile coords to source; assume tile origin x1,y1
        fb=[x1+bx[0], y1+bx[1], x1+bx[2], y1+bx[3]]
        by_src.setdefault(src,[]).append({'xyxy':fb,'conf':b['conf'],'tile':stem})

manifest=[]
for src, cands in sorted(by_src.items()):
    split=split_of.get(src,'?')
    merged=nms(cands,0.45)
    existing,W,H=read_existing(src)
    # classify candidate vs existing
    for c in merged:
        best=max([iou(c['xyxy'],e) for e in existing], default=0)
        c['best_iou_existing']=best
        c['status']='new' if best<0.3 else ('matched' if best>=0.5 else 'uncertain')
    # source candidate json
    (OUT/'source_candidates'/f'{src}.json').write_text(json.dumps({'source':src,'split':split,'image_size':[W,H],'existing_boxes':existing,'candidates':merged},ensure_ascii=False,indent=2),encoding='utf-8')
    # source YOLO merged candidates
    lines=[]
    for c in merged:
        x1,y1,x2,y2=c['xyxy']; cx=(x1+x2)/2/W; cy=(y1+y2)/2/H; w=(x2-x1)/W; h=(y2-y1)/H
        if w<=0 or h<=0: continue
        lines.append(f'0 {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}')
    (OUT/'source_merged_labels'/f'{src}.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    # review overlay
    im=Image.open(ROOT/'allbig_yolo'/'images'/f'{src}.JPG').convert('RGB'); d=ImageDraw.Draw(im)
    for e in existing: d.rectangle(e,outline=(0,80,255),width=2)
    for c in merged:
        col=(255,0,0) if c['status']=='new' else ((0,180,0) if c['status']=='matched' else (255,140,0))
        d.rectangle(c['xyxy'],outline=col,width=2)
    d.text((10,10),f'{src} existing={len(existing)} candidates={len(merged)} new={sum(c["status"]=="new" for c in merged)}',fill=(255,255,0))
    im.thumbnail((1800,1800))
    im.save(OUT/'overlays'/f'{split}_{src}_review.jpg',quality=88)
    manifest.append({'split':split,'source':src,'existing':len(existing),'candidates':len(merged),'new':sum(c['status']=='new' for c in merged),'uncertain':sum(c['status']=='uncertain' for c in merged),'matched':sum(c['status']=='matched' for c in merged)})

with (OUT/'review_manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['split','source','existing','candidates','new','uncertain','matched']); w.writeheader(); w.writerows(manifest)
print('sources',len(manifest),'candidates',sum(m['candidates'] for m in manifest),'new',sum(m['new'] for m in manifest))
