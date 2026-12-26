#!/usr/bin/env python3
"""合并所有 com 可注册清单 -> com 可注册库(白名单). gzip -> site5/data/reg/com.json.gz
数据格式特殊: 存"可注册"域名, 页面命中=可注册(与zone后缀的黑名单相反)."""
import csv, re, gzip, json, os, openpyxl
SRC='/home/c1'
OUT='/home/c1/domain_search_project/site5/data/reg/com.json.gz'
DOMAIN=re.compile(r'^[a-z0-9][a-z0-9-]{0,5}\.com$')
free=set()

def add(d):
    d=d.strip().lower().rstrip('.')
    if DOMAIN.match(d): free.add(d)

# 1. 4位全量可注册
for p in [f'{SRC}/4位com全部可注册列表.csv']:
    if os.path.exists(p):
        for r in csv.reader(open(p,encoding='utf-8-sig')):
            if r: add(r[0])
# 2. 重复字母可注册
for p in [f'{SRC}/重复字母可注册com清单.csv']:
    if os.path.exists(p):
        for r in csv.reader(open(p,encoding='utf-8-sig')):
            if r: add(r[0])
# 3. 含xie(注意脏数据 xxx.com.com,过滤掉)
for p in [f'{SRC}/含xie可注册com清单.csv']:
    if os.path.exists(p):
        for r in csv.reader(open(p,encoding='utf-8-sig')):
            if r: add(r[0])
# 4. 5位样本(md里的反引号域名)
for p in [f'{SRC}/free_5letter_com_sample.md']:
    if os.path.exists(p):
        for d in re.findall(r'`([a-z0-9]+\.com)`',open(p).read()): add(d)
# 5. xlsx 真可注册清单
for p in [f'{SRC}/RDAP验证真可注册清单.xlsx', f'{SRC}/4位真可注册_4029个.xlsx']:
    if os.path.exists(p):
        try:
            wb=openpyxl.load_workbook(p,read_only=True)
            for row in wb.active.iter_rows(values_only=True):
                for c in row:
                    if isinstance(c,str): add(c)
        except Exception as e: print('xlsx err',p,e)
# 6. 六因子5位
for p in [f'{SRC}/5位com可注册_六因子排序.csv']:
    if os.path.exists(p):
        for r in csv.reader(open(p,encoding='utf-8-sig')):
            if r: add(r[0])

free=sorted(free)
with gzip.GzipFile(OUT,'wb',mtime=0) as f:
    f.write(json.dumps(free,separators=(',',':')).encode())
print('com 可注册库:',len(free),'条 ->',OUT)
from collections import Counter
print('按长度:',dict(Counter(len(d.split('.')[0]) for d in free)))
print('样例:',free[:5])
