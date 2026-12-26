#!/usr/bin/env python3
"""大 zone 并行分块下载: N个连接各下一段,合并. 绕过单连接限速."""
import os, ssl, time, subprocess, urllib.request, urllib.error, gzip, io
from concurrent.futures import ThreadPoolExecutor, as_completed
TOKF='/home/c1/domain_search_project/data/.icann_token'
OUT='/home/c1/zonefiles'
CTX=ssl.create_default_context()
N=12  # 12个并发段

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],stdout=subprocess.DEVNULL)

def opener():
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))

def get_size(t):
    req=urllib.request.Request(f'https://czds-api.icann.org/czds/downloads/{t}.zone',
        headers={'Accept':'application/json','Authorization':'Bearer '+tok(),'Range':'bytes=0-0'})
    with opener().open(req,timeout=60) as r:
        cr=r.headers.get('Content-Range')
        return int(cr.split('/')[-1]) if cr and '/' in cr else None

def fetch_seg(t,start,end,segfile):
    if os.path.exists(segfile) and os.path.getsize(segfile)==end-start+1:
        return ('skip',segfile,0)
    need=end-start+1
    for att in range(8):
        try:
            req=urllib.request.Request(f'https://czds-api.icann.org/czds/downloads/{t}.zone',
                headers={'Accept':'application/json','Authorization':'Bearer '+tok(),'Range':f'bytes={start}-{end}'})
            with opener().open(req,timeout=180) as r:
                data=r.read()
            if len(data)!=need: raise ValueError(f'len {len(data)}!={need}')
            open(segfile,'wb').write(data)
            return ('ok',segfile,len(data))
        except urllib.error.HTTPError as e:
            if e.code==401: reauth(); time.sleep(1); continue
            if e.code==416: return ('ok',segfile,0)
            time.sleep(2*(att+1))
        except Exception:
            time.sleep(2*(att+1))
    return ('fail',segfile,0)

def download(t):
    final=f'{OUT}/{t}.txt.gz'
    if os.path.exists(final) and os.path.getsize(final)>1000:
        try:
            with gzip.open(final,'rb') as f: f.read(1)
            return ('skip',t,0)
        except: pass
    size=get_size(t)
    if not size: return ('nosize',t,0)
    segdir=f'{OUT}/.seg_{t}'
    os.makedirs(segdir,exist_ok=True)
    seg=size//N
    ranges=[]
    for i in range(N):
        s=i*seg; e=(size-1) if i==N-1 else (i+1)*seg-1
        ranges.append((s,e,f'{segdir}/{i:03d}'))
    # 并行下载各段
    with ThreadPoolExecutor(max_workers=N) as ex:
        futs=[ex.submit(fetch_seg,t,s,e,f) for s,e,f in ranges]
        results=[f.result() for f in futs]
    if any(r[0]=='fail' for r in results):
        return ('segfail',t,sum(1 for r in results if r[0]=='fail'))
    # 按顺序合并
    tmp=f'{OUT}/.{t}.merge'
    with open(tmp,'wb') as out:
        for s,e,f in ranges:
            out.write(open(f,'rb').read())
    try:
        with gzip.open(tmp,'rb') as g: g.read(1)
    except Exception as ex:
        return ('badgz',t,str(ex)[:40])
    os.rename(tmp,final)
    # 清理段
    import shutil; shutil.rmtree(segdir,ignore_errors=True)
    return ('ok',t,os.path.getsize(final))

def main():
    missing="xyz top site shop pro org one mobi ltd lol live life info dev cat biz bio bet app".split()
    for t in missing:
        t0=time.time()
        try:
            st,tt,info=download(t)
            sz=f'{info//1024//1024}MB' if isinstance(info,int) and info>1024*1024 else info
            print(f'[{tt}] {st} {sz} ({time.time()-t0:.0f}s)',flush=True)
        except Exception as e:
            print(f'[{t}] ERR {type(e).__name__}:{str(e)[:60]}',flush=True)
    print('PARALLEL DONE',flush=True)
main()
