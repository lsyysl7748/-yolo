# -*- coding: utf-8 -*-
from pathlib import Path
import os, shutil
src=Path(r'D:\work\lsy\tea_shoot\datasets')
fh=Path(r'D:\work\lsy\tea_shoot\final_high')
out=Path(r'D:\work\lsy\tea_shoot\datasets_final_high')
(out/'images').mkdir(parents=True,exist_ok=True); (out/'labels').mkdir(parents=True,exist_ok=True)
for p in (src/'images').glob('*.jpg'):
    dst=out/'images'/p.name
    if not dst.exists():
        try: os.link(p,dst)
        except OSError: shutil.copy2(p,dst)
for p in (fh/'tiles').glob('*.txt'):
    shutil.copy2(p,out/'labels'/p.name)
for split in ['train','val','test']:
    names=[l.strip() for l in (fh/'final_split'/f'{split}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    lines=[str(out/'images'/f'{n}.jpg') for n in names]
    (out/f'{split}.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
yaml=Path(r'D:\work\lsy\tea_shoot\work\data_final_high.yaml')
yaml.write_text(f"path: {out.as_posix()}\ntrain: {(out/'train.txt').as_posix()}\nval: {(out/'val.txt').as_posix()}\ntest: {(out/'test.txt').as_posix()}\nnames:\n  0: shoot\n",encoding='utf-8')
print('images',len(list((out/'images').glob('*.jpg'))))
print('labels',len(list((out/'labels').glob('*.txt'))))
for s in ['train','val','test']: print(s,len([l for l in (out/f'{s}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]))
