#!/usr/bin/env python3
"""把 reg/*.json 逐个 gzip 成 .json.gz,页面用 DecompressionStream 解压."""
import glob, gzip, os, json, time
SRC='/home/c1/domain_search_project/data/reg'
OUT='/home/c1/domain_search_project/site3/data/reg'
os.makedirs(OUT,exist_ok=True)

def main():
    files=sorted(glob.glob(SRC+'/*.json'))
    tot_raw=tot_gz=0
    for i,p in enumerate(files,1):
        name=os.path.basename(p)
        data=open(p,'rb').read()
        with open(f'{OUT}/{name}.gz','wb') as f:
            with gzip.GzipFile(fileobj=f,mode='wb',compresslevel=6,mtime=0) as g:
                g.write(data)
        gs=os.path.getsize(f'{OUT}/{name}.gz')
        tot_raw+=len(data); tot_gz+=gs
        if i%20==0: print(f'[{i}/{len(files)}] {name} {len(data)//1024}KB->{gs//1024}KB',flush=True)
    import shutil
    shutil.copy('/home/c1/domain_search_project/data/reg_meta.json',f'{OUT}/../reg_meta.json')
    print(f'DONE raw={tot_raw//1024//1024}MB gz={tot_gz//1024//1024}MB ratio={tot_gz/tot_raw*100:.0f}%',flush=True)
main()
