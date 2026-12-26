#!/usr/bin/env python3
"""合并本地已 RDAP 验证的可注册域名 -> 统一 schema + 前端检索分片."""
import csv, glob, json, os, re
from collections import OrderedDict

SRC_DIR = '/home/c1'
OUT = '/home/c1/domain_search_project/data'
DOMAIN_RE = re.compile(r'^[a-z0-9-]+\.[a-z]{2,}$')

def load_csv(path, domain_col=0):
    out=[]
    with open(path, encoding='utf-8-sig') as f:
        for row in csv.reader(f):
            if not row: continue
            d=row[domain_col].strip().lower()
            if DOMAIN_RE.match(d): out.append(d)
    return out

def main():
    sources = {
        '重复字母可注册com清单.csv': 'repeat-letter',
        '4位com全部可注册列表.csv': '4-letter',
        '4同字母可注册com_145个.csv': '4-same',
        '含xie可注册com清单.csv': 'keyword-xie',
        '5位com可注册_六因子排序.csv': 'curated-5',
        '4位com优质域名_TOP100.csv': 'top-picks',
    }
    seen=OrderedDict()
    stats={}
    for fn, tag in sources.items():
        p=os.path.join(SRC_DIR,fn)
        if not os.path.exists(p): 
            print('MISSING',fn); continue
        ds=load_csv(p)
        stats[tag]=len(ds)
        for d in ds:
            seen.setdefault(d, {'domain':d,'tld':d.rsplit('.',1)[-1],'tags':[]})
            if tag not in seen[d]['tags']: seen[d]['tags'].append(tag)
    records=list(seen.values())
    os.makedirs(OUT,exist_ok=True)
    with open(OUT+'/all.json','w') as f:
        json.dump(records,f,ensure_ascii=False,separators=(',',':'))
    # 按 tld 分片
    by_tld={}
    for r in records: by_tld.setdefault(r['tld'],[]).append(r['domain'])
    for tld, ds in by_tld.items():
        with open(f'{OUT}/tld_{tld}.json','w') as f:
            json.dump(ds,f,separators=(',',':'))
    meta={'total':len(records),'by_source':stats,'by_tld':{k:len(v) for k,v in by_tld.items()},'generated':'local-verified'}
    with open(OUT+'/meta.json','w') as f: json.dump(meta,f,ensure_ascii=False,indent=2)
    print('TOTAL',len(records))
    print(json.dumps(meta,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
