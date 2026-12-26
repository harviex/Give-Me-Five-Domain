#!/usr/bin/env python3
"""补下失败的 zone：低并发(3) + 更稳的单连接 + gzip校验。已存在的自动跳过。"""
import os, json, time, ssl, subprocess, urllib.request, urllib.error, gzip, io
from concurrent.futures import ThreadPoolExecutor, as_completed
TOKF='/home/c1/domain_search_project/data/.icann_token'
OUT='/home/c1/zonefiles'
CTX=ssl.create_default_context()

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],stdout=subprocess.DEVNULL)

def fetch(t):
    path=f'{OUT}/{t}.txt.gz'
    if os.path.exists(path) and os.path.getsize(path)>200:
        # 校验已有文件
        try:
            with gzip.open(path,'rb') as f: f.read(1)
            return ('skip',t,0)
        except: pass
    url=f'https://czds-api.icann.org/czds/downloads/{t}.zone'
    for attempt in range(6):
        try:
            req=urllib.request.Request(url,headers={'Accept':'application/json','Authorization':'Bearer '+tok(),
                'Connection':'close'})
            op=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
            with op.open(req,timeout=400) as r:
                data=r.read()  # 完整读取
            if len(data)<200: raise ValueError('small %d'%len(data))
            gzip.GzipFile(fileobj=io.BytesIO(data)).read(1)
            open(path,'wb').write(data)
            return ('ok',t,len(data))
        except urllib.error.HTTPError as e:
            if e.code==401: reauth(); time.sleep(1); continue
            if e.code==404: return ('nozone',t,0)
            if attempt<5: time.sleep(3*(attempt+1)); continue
            return ('fail',t,f'HTTP{e.code}')
        except Exception as e:
            if attempt<5: time.sleep(3*(attempt+1)); continue
            return ('fail',t,f'{type(e).__name__}')
    return ('fail',t,'?')

def main():
    tlds=[t for t,s in json.load(open('/home/c1/domain_search_project/data/approved_tlds.json'))]
    stats={'ok':0,'skip':0,'fail':0,'nozone':0}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs={ex.submit(fetch,t):t for t in tlds}
        for i,f in enumerate(as_completed(futs),1):
            st,t,info=f.result(); stats[st]=stats.get(st,0)+1
            if st!='skip':
                sz=f'{info//1024}KB' if isinstance(info,int) else info
                print(f'[{i}/{len(tlds)}] {st} {t} {sz}',flush=True)
    print('FINAL',json.dumps(stats),'files=',len([x for x in os.listdir(OUT) if x.endswith('.txt.gz')]))
main()
