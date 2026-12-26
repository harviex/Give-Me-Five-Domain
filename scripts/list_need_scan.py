#!/usr/bin/env python3
"""基于已存的 all_tlds.json,列出未批准的常见后缀 + 国家码清单."""
import json
from collections import Counter
items=json.load(open('/home/c1/domain_search_project/data/all_tlds.json'))
status=lambda it: it.get('currentStatus','').lower()
name=lambda it: it.get('tld','').lower()
approved={name(it) for it in items if status(it)=='approved'}

print('=== CZDS 全量状态 ===')
print(dict(Counter(status(it) for it in items)))
print('已批准(app):',len(approved),'| 可申请(avail):',sum(1 for it in items if status(it)=='available'),'| 审批中(pending):',sum(1 for it in items if status(it)=='pending'))

# 用户要的:未批准的高价值常见 gTLD(全球通用后缀,排除品牌私有后缀)
# 常见通用后缀清单(人工精选,非品牌)
common_g="com net org edu gov mil int info biz name pro xyz top site online store club live shop tech space website cloud email app dev ai io co tv me tv cc ly im fm gg io am ly".split()
print('\n=== 你提到的 com/net 及常见通用后缀:状态 ===')
for t in dict.fromkeys(common_g):
    s=next((status(it) for it in items if name(it)==t),'CZDS不发')
    mark='✓已批' if t in approved else ('◌审批中' if s=='pending' else ('×可申请未提交' if s=='available' else '×CZDS不发'))
    print(f'  .{t:8s} {mark}')

# 未批准 but 常见/短/有意义的 gTLD,挑 3字母常见词和4字母
print('\n=== 未批准的短后缀(3字母常见词,可申请)计数 ===')
unavail3=[name(it) for it in items if status(it)=='available' and len(name(it))==3 and name(it).isalpha()]
print('3字母可申请后缀数:',len(unavail3))
print('样例:',unavail3[:60])

# 国家码:确认都不在CZDS
cc="us uk de fr jp cn ca au br in nl it es kr tw hk sg ch se no fi dk pl ru at be mx ar za nz tr id th my ph vn il ae sa ie cz gr pt hu ro ua co cl pe".split()
print('\n=== 常见国家码 ccTLD（全部需单独找 registry / 脚本扫）===')
print('全部不在CZDS:', all(c not in {name(it) for it in items} for c in cc))
print('列表:', ' '.join('.'+c for c in cc))
