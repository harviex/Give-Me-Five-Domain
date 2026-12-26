#!/usr/bin/env python3
"""脚本扫 6 个国家码后缀的已注册域名(NS记录法),生成 reg/<tld>.json.gz.
DNS判已注册(有NS)准确; 判可注册有误判,所以只把"确认已注册"的入库,
未入库的默认可注册(与页面默认逻辑一致)."""
import os, gzip, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor

TLDS=['ac','co','me','mx','nz','sh']
OUT='/home/c1/domain_search_project/site5/data/reg'
CHARS='abcdefghijklmnopqrstuvwxyz0123456789'
resolver=['8.8.8.8','1.1.1.1','223.5.5.5']

def query_ns(name):
    try:
        p=subprocess.run(['dig','+short','NS',name,'@'+resolver[hash(name)%len(resolver)]],
                         capture_output=True,text=True,timeout=5)
        return bool(p.stdout.strip())
    except: return None  # 未知

def scan_tld(tld,maxlen=4):
    registered=[]
    total=0
    # 只扫1-4位(5位36^5=6000万太多),前缀≤5位但扫到4位覆盖绝大多数有价值域名
    for L in range(1,maxlen+1):
        import itertools
        for tup in itertools.product(CHARS,repeat=L):
            name=''.join(tup)+'.'+tld
            total+=1
            if query_ns(name): registered.append(''.join(tup))
            if total%2000==0: print(f'  .{tld} 进度 {total} 已注册{len(registered)}',flush=True)
    return registered

def main():
    # 只扫1-3位(28.8万次,约1小时);前缀4-5位留给后续或默认可注册
    for tld in TLDS:
        out=f'{OUT}/{tld}.json.gz'
        if os.path.exists(out): print(f'.{tld} 已存在,跳过'); continue
        t0=time.time()
        reg=scan_tld(tld,maxlen=3)
        with gzip.GzipFile(out,'wb',mtime=0) as f:
            f.write(json.dumps(reg,separators=(',',':')).encode())
        print(f'.{tld} 完成: {len(reg)} 已注册 / 3位扫描 耗时{time.time()-t0:.0f}s',flush=True)
    print('SCAN DONE',flush=True)
main()
