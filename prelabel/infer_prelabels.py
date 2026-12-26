# -*- coding: utf-8 -*-
import json, time
from pathlib import Path
from ultralytics import YOLO

MODEL = r'D:\work\lsy\tea_shoot\runs\prelabel_yolo11n_high50\weights\best.pt'
LIST = r'D:\work\lsy\tea_shoot\work\prelabel_tiles.txt'
OUT = Path(r'D:\work\lsy\tea_shoot\prelabel_preds')
OUT.mkdir(parents=True, exist_ok=True)
imgs = [l.strip() for l in Path(LIST).read_text(encoding='utf-8').splitlines() if l.strip()]
print('model',MODEL,'images',len(imgs),flush=True)
m = YOLO(MODEL)
preds = {}
t0=time.time()
for i, img in enumerate(imgs,1):
    r = m.predict(source=img, imgsz=640, conf=0.05, iou=0.5, max_det=300, device=0, verbose=False)[0]
    stem = Path(img).stem
    boxes=[]
    if r.boxes is not None and len(r.boxes):
        xyxy = r.boxes.xyxy.cpu().numpy().tolist()
        conf = r.boxes.conf.cpu().numpy().tolist()
        cls = r.boxes.cls.cpu().numpy().astype(int).tolist()
        for b,c,k in zip(xyxy,conf,cls):
            boxes.append({'xyxy':[float(x) for x in b], 'conf':float(c), 'cls':int(k)})
    preds[stem]={'image':img,'boxes':boxes}
    if i%200==0:
        print('done',i,'/',len(imgs),'elapsed',round(time.time()-t0,1),flush=True)
out=OUT/'preds_tiles.json'
out.write_text(json.dumps(preds,ensure_ascii=False),encoding='utf-8')
print('saved',out,'tiles',len(preds),'boxes',sum(len(v['boxes']) for v in preds.values()),'elapsed',round(time.time()-t0,1),flush=True)
