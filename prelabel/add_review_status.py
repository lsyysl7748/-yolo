# -*- coding: utf-8 -*-
import csv
from pathlib import Path
D=Path(r'D:\deepseek\prelabel_work\deliverable')
rows=list(csv.DictReader((D/'review_candidates_tiered.csv').open(encoding='utf-8-sig')))
for r in rows:
    if r['status']=='matched': r['review_status']='existing'
    elif r['status']=='uncertain': r['review_status']='pending_geometry'
    elif r['tier']=='low': r['review_status']='ignored_low_confidence'
    else: r['review_status']='pending_human'
    r['human_decision']=''
fields=list(rows[0].keys())
with (D/'review_candidates_tiered.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print('updated',len(rows),fields)
