#!/usr/bin/env python3
"""大 zone 分块下载(Range),断点续传,绕开 IncompleteRead."""
import os, json, ssl, time, subprocess, urllib.request, urllib.error, gzip, io
TOKF='/home/c1/domain_search_project/data/.icann_token'
OUT='/home/c1/zonefiles'
CTX=ssl.create_default_context()
CHUNK=2*1024*1024  # 2MB

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],stdout=subprocess.DEVNULL)

def get_size(t):
    req=urllib.request.Request(f'https://czds-api.icann.org/czds/downloads/{t}.zone',
        headers={'Accept':'application/json','Authorization':'Bearer '+tok(),'Range':'bytes=0-0'},method='GET')
    op=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
    with op.open(req,timeout=60) as r:
        cr=r.headers.get('Content-Range')
        if cr and '/' in cr: return int(cr.split('/')[-1])
        return None

def fetch_chunk(t,start,end):
    req=urllib.request.Request(f'https://czds-api.icann.org/czds/downloads/{t}.zone',
        headers={'Accept':'application/json','Authorization':'Bearer '+tok(),'Range':f'bytes={start}-{end}'})
    op=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
    with op.open(req,timeout=120) as r:
        return r.read()

def download(t):
    final=f'{OUT}/{t}.txt.gz'
    if os.path.exists(final) and os.path.getsize(final)>1000:
        try:
            with gzip.open(final,'rb') as f: f.read(1)
            return ('skip',t,0)
        except: pass
    tmp=f'{OUT}/.{t}.part'
    size=get_size(t)
    if not size: return ('nosize',t,0)
    # 断点: 已有多少
    have=os.path.getsize(tmp) if os.path.exists(tmp) else 0
    print(f'  {t}: 总{size//1024//1024}MB 已有{have//1024//1024}MB',flush=True)
    with open(tmp,'ab') as f:
        while have<size:
            end=min(have+CHUNK-1,size-1)
            ok=False
            for att in range(6):
                try:
                    data=fetch_chunk(t,have,end)
                    if len(data)!=end-have+1: raise ValueError(f'len {len(data)}!={end-have+1}')
                    f.write(data); f.flush()
                    have=end+1; ok=True; break
                except urllib.error.HTTPError as e:
                    if e.code==401: reauth(); time.sleep(1); continue
                    if e.code==416: ok=True; have=size; break  # 越界=已完成
                    time.sleep(2*(att+1))
                except Exception:
                    time.sleep(2*(att+1))
            if not ok: return ('fail',t,f'stuck at {have}')
    # 校验+改名
    try:
        with gzip.open(tmp,'rb') as f: f.read(1)
    except Exception as e:
        return ('badgz',t,str(e)[:40])
    os.rename(tmp,final)
    return ('ok',t,os.path.getsize(final))

def main():
    tlds=[t for t,s in json.load(open('/home/c1/domain_search_project/data/approved_tlds.json'))]
    for t in tlds:
        p=f'{OUT}/{t}.txt.gz'
        if os.path.exists(p) and os.path.getsize(p)>1000: continue  # 已下的跳过
        try:
            st,tt,info=download(t)
            sz=f'{info//1024//1024}MB' if isinstance(info,int) and info>1024*1024 else info
            print(f'[{tt}] {st} {sz}',flush=True)
        except Exception as e:
            print(f'[{t}] ERR {type(e).__name__}:{str(e)[:60]}',flush=True)
    print('CHUNK DONE files=',len([x for x in os.listdir(OUT) if x.endswith('.txt.gz')]),flush=True)
main()
