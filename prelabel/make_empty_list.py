# -*- coding: utf-8 -*-
from pathlib import Path
import csv
D=Path(r'D:\deepseek\prelabel_work\deliverable')
rows=list(csv.DictReader(open(r'D:\deepseek\prelabel_work\prelabel_manifest.csv',encoding='utf-8-sig')))
for r in rows:
    for sub in ['tiles_high','tiles_medium']:
        p=D/sub/(r['tile']+'.txt')
        if not p.exists(): p.write_text('',encoding='utf-8')
empty=[]; nonempty=0
for r in rows:
    th=(D/'tiles_high'/(r['tile']+'.txt')).read_text(encoding='utf-8',errors='ignore').strip()
    tm=(D/'tiles_medium'/(r['tile']+'.txt')).read_text(encoding='utf-8',errors='ignore').strip()
    if not th and not tm: empty.append(r)
    else: nonempty+=1
with (D/'retained_empty_tiles.csv').open('w',newline='',encoding='utf-8-sig') as f:
    fn=['split','source','tile','source_full_boxes','current_tile_boxes','reason']
    w=csv.DictWriter(f,fieldnames=fn); w.writeheader(); w.writerows([{k:r[k] for k in fn} for r in empty])
print('prelabel',len(rows),'nonempty',nonempty,'retained_empty',len(empty))
