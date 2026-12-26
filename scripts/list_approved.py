#!/usr/bin/env python3
"""查询 ICANN CZDS 已批准的 TLD 列表."""
import json, urllib.request, ssl
TOK=open('/home/c1/domain_search_project/data/.icann_token').read().strip()
def main():
    body=json.dumps({'status':'Approved','filter':None,'pagination':{'size':300,'page':0},'sort':{'field':'created','direction':'desc'}}).encode()
    req=urllib.request.Request('https://czds-api.icann.org/czds/requests/all',data=body,
        headers={'Content-Type':'application/json','Accept':'application/json','Authorization':'Bearer '+TOK},method='POST')
    with urllib.request.urlopen(req,timeout=40,context=ssl.create_default_context()) as r:
        d=json.loads(r.read())
    # 探查结构
    print('keys:',list(d.keys()) if isinstance(d,dict) else type(d))
    items = d.get('content') or d.get('requests') or d.get('results') or (d if isinstance(d,list) else [])
    print('count:',len(items))
    tlds=[]
    for it in items:
        t=it.get('tldName') or it.get('tld') or it.get('name')
        s=it.get('status') or it.get('requestStatus')
        if t: tlds.append((t,s))
    print('sample:',tlds[:15])
    json.dump(tlds,open('/home/c1/domain_search_project/data/approved_tlds.json','w'))
    print('saved',len(tlds),'tlds')
main()
