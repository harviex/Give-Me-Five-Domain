#!/usr/bin/env python3
"""批量下载 ICANN CZDS zone 文件. token 401 时自动重新认证续传."""
import os, json, time, urllib.request, ssl, subprocess
TOKF='/home/c1/domain_search_project/data/.icann_token'
OUT='/home/c1/zonefiles'
os.makedirs(OUT,exist_ok=True)

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'])
def download(tld, token):
    url=f'https://czds-api.icann.org/czds/downloads/{tld}.zone'
    req=urllib.request.Request(url,headers={'Accept':'application/json','Authorization':'Bearer '+token})
    with urllib.request.urlopen(req,timeout=120,context=ssl.create_default_context()) as r:
        return r.read()

def main():
    tlds=[t for t,s in json.load(open('/home/c1/domain_search_project/data/approved_tlds.json'))]
    done=set(f[:-7] for f in os.listdir(OUT) if f.endswith('.txt.gz'))
    ok=fail=skip=0
    for i,t in enumerate(tlds):
        if t in done: skip+=1; continue
        for attempt in range(3):
            try:
                data=download(t,tok())
                if len(data)<200: raise ValueError('too small %d'%len(data))
                open(f'{OUT}/{t}.txt.gz','wb').write(data)
                ok+=1; print(f'[{i+1}/{len(tlds)}] OK {t} {len(data)//1024}KB',flush=True); break
            except urllib.error.HTTPError as e:
                if e.code==401 and attempt<2: reauth(); continue
                print(f'[{i+1}] FAIL {t} HTTP{e.code}',flush=True); fail+=1; break
            except Exception as e:
                if attempt<2: time.sleep(2); continue
                print(f'[{i+1}] FAIL {t} {type(e).__name__}:{str(e)[:60]}',flush=True); fail+=1; break
        time.sleep(0.3)
    print(f'DONE ok={ok} fail={fail} skip={skip} total_files={len(os.listdir(OUT))}')
main()
