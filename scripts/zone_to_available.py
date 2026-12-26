#!/usr/bin/env python3
"""全量 zone -> 可注册域名。枚举短域名空间(1-5位),减去zone里已注册的。"""
import gzip, os, sys, json, itertools, time
ZDIR='/home/c1/zonefiles'
OUT='/home/c1/domain_search_project/data'
CHARS='abcdefghijklmnopqrstuvwxyz0123456789'

def registered_set(tld):
    """从 zone 提取该后缀已注册的二级域名(NS/SOA记录里的名字)."""
    reg=set()
    path=f'{ZDIR}/{tld}.txt.gz'
    suffix=('.'+tld+'.').encode()
    with gzip.open(path,'rb') as f:
        for line in f:
            # zone 格式: name ttl in type value ; name 形如 xxx.xxx.
            parts=line.split(b'\t',1)
            if len(parts)<2: continue
            name=parts[0]
            if name.endswith(suffix):
                label=name[:-len(suffix)]
                if label and b'.' not in label:  # 只取二级,不含 www.xxx 之类
                    reg.add(label)
    return reg

def available_for(tld, maxlen=5):
    reg=registered_set(tld)
    out=[]
    for L in range(1,maxlen+1):
        for tup in itertools.product(CHARS, repeat=L):
            name=''.join(tup)
            if name not in reg:
                out.append(name+'.'+tld)
    return out, len(reg)

def main():
    tlds=sys.argv[1:] or ['xxx']
    allout={}
    for tld in tlds:
        if not os.path.exists(f'{ZDIR}/{tld}.txt.gz'):
            print('SKIP no file',tld); continue
        t=time.time()
        avail, nreg=available_for(tld, maxlen=5)
        allout[tld]=avail
        print(f'{tld}: 已注册={nreg} 可注册(1-5位)={len(avail)} 耗时{time.time()-t:.1f}s',flush=True)
    # 分片保存
    for tld,ds in allout.items():
        with open(f'{OUT}/avail_{tld}.json','w') as f: json.dump(ds,f,separators=(',',':'))
if __name__=='__main__': main()
