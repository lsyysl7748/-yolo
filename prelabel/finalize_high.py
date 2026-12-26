# -*- coding: utf-8 -*-
import csv, shutil
from pathlib import Path
D=Path(r'D:\deepseek\prelabel_work\deliverable')
rows=list(csv.DictReader((D/'review_candidates_tiered.csv').open(encoding='utf-8-sig')))
accepted=0
for r in rows:
    if r['status']=='new' and r['tier']=='high':
        r['human_decision']='accept'; r['review_status']='human_approved_high'; accepted+=1
# rewrite csv
fields=list(rows[0].keys())
with (D/'review_candidates_tiered.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print('accepted high new',accepted)
# build final_high dataset labels: existing + accepted high
ROOT=Path(r'D:\data1\data'); OUT=Path(r'D:\deepseek\prelabel_work\final_high'); (OUT/'sources').mkdir(parents=True,exist_ok=True); (OUT/'tiles').mkdir(parents=True,exist_ok=True)
# existing tile labels copy
for p in (ROOT/'datasets'/'labels').glob('*.txt'):
    if p.stem=='classes': continue
    shutil.copy2(p, OUT/'tiles'/p.name)
# overwrite prelabel tiles with high package labels
for p in (D/'tiles_high').glob('*.txt'): shutil.copy2(p, OUT/'tiles'/p.name)
# existing source labels copy
for p in (ROOT/'allbig_yolo'/'labels').glob('*.txt'):
    if p.stem=='classes': continue
    shutil.copy2(p, OUT/'sources'/p.name)
# overwrite sources with high package labels
for p in (D/'labels_high_sources').glob('*.txt'): shutil.copy2(p, OUT/'sources'/p.name)
print('final_high tiles',len(list((OUT/'tiles').glob('*.txt'))),'sources',len(list((OUT/'sources').glob('*.txt'))))
