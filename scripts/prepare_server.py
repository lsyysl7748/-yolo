from pathlib import Path
import csv, ntpath
root=Path(r'D:\work\lsy\tea_shoot')
ds=root/'datasets'
work=root/'work'
for split in ['train','val','test']:
    names=[ntpath.basename(l.strip()) for l in (work/f'{split}_high.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    paths=[str(ds/'images'/n) for n in names]
    (work/f'{split}_high_server.txt').write_text('\n'.join(paths)+'\n',encoding='utf-8')
    print(split,len(paths),'exists',sum((ds/'images'/n).exists() for n in names),'labels',sum((ds/'labels'/(Path(n).stem+'.txt')).exists() for n in names))
yaml=work/'data_high.yaml'
yaml.write_text(f"path: {ds.as_posix()}\ntrain: {(work/'train_high_server.txt').as_posix()}\nval: {(work/'val_high_server.txt').as_posix()}\ntest: {(work/'test_high_server.txt').as_posix()}\nnames:\n  0: shoot\n",encoding='utf-8')
print(yaml.read_text())
# prelabel tiles
rows=list(csv.DictReader((work/'prelabel_manifest.csv').open(encoding='utf-8-sig')))
paths=[str(ds/'images'/f"{r['tile']}.jpg") for r in rows]
(work/'prelabel_tiles.txt').write_text('\n'.join(paths)+'\n',encoding='utf-8')
print('prelabel',len(paths),'exists',sum(Path(p).exists() for p in paths))
