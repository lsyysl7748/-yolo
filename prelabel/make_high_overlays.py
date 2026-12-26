# -*- coding: utf-8 -*-
import json, csv
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(r'D:\data1\data'); REV=Path(r'D:\deepseek\prelabel_work\review_package'); OUT=Path(r'D:\deepseek\prelabel_work\deliverable')
rows=list(csv.DictReader((OUT/'review_candidates_tiered.csv').open(encoding='utf-8-sig')))
by={}
for r in rows:
    if r['status']=='new' and r['tier'] in ('high','medium'): by.setdefault(r['source'],[]).append(r)
for src,rs in sorted(by.items()):
    j=json.loads((REV/'source_candidates'/f'{src}.json').read_text(encoding='utf-8'))
    split=j['split']; existing=j['existing_boxes']
    im=Image.open(ROOT/'allbig_yolo'/'images'/f'{src}.JPG').convert('RGB'); d=ImageDraw.Draw(im)
    for b in existing: d.rectangle(b,outline=(0,80,255),width=2)
    for r in rs:
        if r['tier']=='high': col=(255,0,0); w=2
        else: col=(255,150,0); w=2
        d.rectangle(list(map(float,[r['x1'],r['y1'],r['x2'],r['y2']])),outline=col,width=w)
    d.text((10,10),f'{src} existing={len(existing)} high={sum(r["tier"]=="high" for r in rs)} medium={sum(r["tier"]=="medium" for r in rs)}',fill=(255,255,0))
    im.thumbnail((2000,2000)); im.save(OUT/'overlays_high'/f'{split}_{src}_high.jpg',quality=88)
print('overlays',len(list((OUT/'overlays_high').glob('*.jpg'))))
