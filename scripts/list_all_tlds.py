#!/usr/bin/env python3
"""查 ICANN CZDS 全部 TLD 状态,筛出常见国家码 + 未批准的主流后缀."""
import json, urllib.request, ssl, subprocess, os
TOKF='/home/c1/domain_search_project/data/.icann_token'
CTX=ssl.create_default_context()

def tok(): return open(TOKF).read().strip()
def reauth():
    subprocess.check_call(['/usr/bin/python3','/home/c1/domain_search_project/scripts/icann_auth.py'],stdout=subprocess.DEVNULL)

def get_tlds():
    for attempt in range(3):
        try:
            req=urllib.request.Request('https://czds-api.icann.org/czds/tlds',
                headers={'Accept':'application/json','Authorization':'Bearer '+tok()})
            opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX),urllib.request.ProxyHandler({}))
            with opener.open(req,timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code==401: reauth(); continue
            raise
    raise RuntimeError('auth failed')

def main():
    d=get_tlds()
    items = d if isinstance(d,list) else (d.get('tlds') or d.get('content') or [])
    json.dump(items,open('/home/c1/domain_search_project/data/all_tlds.json','w'))
    from collections import Counter
    # 探查字段
    if items:
        print('字段样例:',list(items[0].keys()))
        print('状态字段值分布:',dict(Counter(str(it.get('currentStatus')) for it in items)))
    status=lambda it: it.get('currentStatus') or it.get('status')
    name=lambda it: it.get('tldName') or it.get('name') or it.get('tld')
    approved={name(it) for it in items if status(it)=='Approved'}
    print('\n批准数:',len(approved))

    # 常见国家码 ccTLD（人工精选主流）
    common_cc="us uk de fr jp cn ca au br in nl it es kr tw hk sg ch se no fi dk pl ru at be mx ar za nz tr id th my ph vn il ae sa ie cz gr pt hu ro ua co cl pe".split()
    print('\n=== 常见国家码 ccTLD（CZDS 是否发放）===')
    print('CZDS内常见cc:', [(c, next((status(it) for it in items if name(it)==c),'不在CZDS')) for c in common_cc if c in {name(it) for it in items}])
    print('不在CZDS的常见cc:', [c for c in common_cc if c not in {name(it) for it in items}])

    # 未批准的 gTLD 里，挑短的（1-4字母，价值高）
    print('\n=== 未批准的高价值短 gTLD（1-4字母,非cc）===')
    short_unapproved=[]
    ccset=set(common_cc)
    for it in items:
        n=name(it); s=status(it)
        if n and s!='Approved' and len(n)<=4 and n not in ccset and n.isalpha():
            short_unapproved.append((n,s))
    print('数量:',len(short_unapproved))
    print(short_unapproved[:80])
main()
