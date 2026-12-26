# -*- coding: utf-8 -*-
import json, csv
from pathlib import Path
REV=Path(r'D:\deepseek\prelabel_work\review_package')
json_files=sorted((REV/'source_candidates').glob('*.json'))
rows=[]; idx=0
for p in json_files:
    d=json.loads(p.read_text(encoding='utf-8'))
    for c in d['candidates']:
        idx+=1
        x1,y1,x2,y2=c['xyxy']
        rows.append({'candidate_id':f'C{idx:06d}','split':d['split'],'source':d['source'],
                     'x1':round(x1,1),'y1':round(y1,1),'x2':round(x2,1),'y2':round(y2,1),
                     'conf':round(c['conf'],4),'best_iou_existing':round(c.get('best_iou_existing',0),3),
                     'status':c.get('status','new'),'decision':''})
out=REV/'review_candidates.csv'
with out.open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()) if rows else ['candidate_id']); w.writeheader(); w.writerows(rows)
print('wrote',out,'candidates',len(rows))
