#!/usr/bin/env python3
"""提交 ICANN CZDS 申请:挑出的通用 3 位后缀."""
import json, urllib.request, ssl, subprocess, time
TOKF='/home/c1/domain_search_project/data/.icann_token'
CTX=ssl.create_default_context()

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],stdout=subprocess.DEVNULL)

# 从 138 个 available 里挑出的通用词(排除品牌私有)
TARGET="bot box buy hot map web now joy ooo pin sky spa tab you yun xin wow rin".split()

def submit(tlds):
    body=json.dumps({'allTlds':False,'tldNames':tlds,
        'reason':'Building a free public index of available short domains for domain research and education.',
        'additionalFtfIps':[],'tcVersion':'1.00'}).encode()
    for attempt in range(3):
        try:
            req=urllib.request.Request('https://czds-api.icann.org/czds/requests/create',data=body,
                headers={'Content-Type':'application/json','Accept':'application/json','Authorization':'Bearer '+tok()},method='POST')
            op=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
            with op.open(req,timeout=40) as r:
                resp=r.read().decode()
            return ('ok',resp[:200])
        except urllib.error.HTTPError as e:
            if e.code==401: reauth(); continue
            return ('err',f'HTTP{e.code} {e.read()[:150].decode(errors="ignore")}')
        except Exception as e:
            if attempt<2: time.sleep(2); continue
            return ('err',f'{type(e).__name__}:{str(e)[:80]}')
    return ('err','auth fail')

def main():
    st,resp=submit(TARGET)
    print('SUBMIT',st,'tlds=',len(TARGET),TARGET)
    print('RESP',resp)
    # 复查状态
    time.sleep(2)
    body=json.dumps({'status':'','filter':None,'pagination':{'size':300,'page':0},'sort':{'field':'created','direction':'desc'}}).encode()
    req=urllib.request.Request('https://czds-api.icann.org/czds/requests/all',data=body,
        headers={'Content-Type':'application/json','Accept':'application/json','Authorization':'Bearer '+tok()},method='POST')
    op=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
    with op.open(req,timeout=40) as r: d=json.loads(r.read())
    sm={it.get('tldName','').lower():it.get('status','') for it in d.get('requests',[])}
    print('复查这些后缀状态:')
    for t in TARGET: print(f'  .{t}: {sm.get(t,"?")}')
main()
