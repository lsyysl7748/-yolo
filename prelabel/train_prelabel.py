# -*- coding: utf-8 -*-
import sys, time
from ultralytics import YOLO
print('START', time.time(), flush=True)
m = YOLO(r'D:\work\lsy\yolo11n.pt')
m.train(
    data=r'D:\work\lsy\tea_shoot\work\data_high.yaml',
    epochs=50, batch=16, imgsz=640, device=0, workers=0,
    project=r'D:\work\lsy\tea_shoot\runs', name='prelabel_yolo11n_high50', exist_ok=False,
    seed=0, deterministic=True, rect=False, cache=False,
    pretrained=True, optimizer='SGD', lr0=0.01, lrf=0.01, momentum=0.937, weight_decay=0.0005,
    warmup_epochs=3.0, cos_lr=False, close_mosaic=10,
    hsv_h=0.015, hsv_s=0.7, hsv_v=0.4, translate=0.1, scale=0.5, flipud=0.0, fliplr=0.5,
    mosaic=1.0, mixup=0.0, copy_paste=0.0, auto_augment='randaugment', erasing=0.4,
    amp=True, val=True, plots=False, save_period=-1, patience=100, verbose=True,
)
print('DONE', time.time(), flush=True)
