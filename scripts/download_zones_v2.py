#!/usr/bin/env python3
"""ICANN CZDS zone 并发下载(直连,8并发,带校验). token过期自动重认证."""
import os, json, time, ssl, subprocess, urllib.request, urllib.error, gzip, io
from concurrent.futures import ThreadPoolExecutor, as_completed
TOKF='/home/c1/domain_search_project/data/.icann_token'
OUT='/home/c1/zonefiles'
os.makedirs(OUT,exist_ok=True)
CTX=ssl.create_default_context()

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],
        stdout=subprocess.DEVNULL)

def fetch(t):
    path=f'{OUT}/{t}.txt.gz'
    if os.path.exists(path): return ('skip',t,0)
    url=f'https://czds-api.icann.org/czds/downloads/{t}.zone'
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers={'Accept':'application/json','Authorization':'Bearer '+tok()})
            opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),
                urllib.request.ProxyHandler({}))  # 直连,不用代理
            with opener.open(req,timeout=300) as r:
                data=r.read()
            if len(data)<200: raise ValueError('small')
            gzip.GzipFile(fileobj=io.BytesIO(data)).read(1)  # 校验gzip
            open(path,'wb').write(data)
            return ('ok',t,len(data))
        except urllib.error.HTTPError as e:
            if e.code==401 and attempt<3: reauth(); time.sleep(1); continue
            if e.code==404: return ('nozone',t,0)
            if attempt<3: time.sleep(2**attempt); continue
            return ('fail',t,f'HTTP{e.code}')
        except Exception as e:
            if attempt<3: time.sleep(2**attempt); continue
            return ('fail',t,type(e).__name__)
    return ('fail',t,'?')

def main():
    tlds=[t for t,s in json.load(open('/home/c1/domain_search_project/data/approved_tlds.json'))]
    stats={'ok':0,'skip':0,'fail':0,'nozone':0}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs={ex.submit(fetch,t):t for t in tlds}
        for i,f in enumerate(as_completed(futs),1):
            st,t,info=f.result()
            stats[st]=stats.get(st,0)+1
            if st in ('ok','fail','nozone'):
                sz=f'{info//1024}KB' if isinstance(info,int) else info
                print(f'[{i}/{len(tlds)}] {st} {t} {sz}',flush=True)
    print('FINAL',json.dumps(stats),'files=',len([x for x in os.listdir(OUT) if x.endswith('.txt.gz')]))
main()
