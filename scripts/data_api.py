#!/usr/bin/env python3
"""数据接入接口: 校验/注册新后缀数据到检索页面.
用法:
  python3 data_api.py validate          # 校验现有数据完整性
  python3 data_api.py add <tld> <file>  # 注册一个新后缀数据(gz或json)
  python3 data_api.py list              # 列出所有后缀数据状态
数据契约:
  data/reg/<tld>.json.gz  = gzip压缩的JSON字符串数组(域名主体, 如 ["apple","google"])
  data/tld_meta.json      = 后缀元数据(source: zone/rdap/script, reg_mode, reg, rdap)
  加数据: 放好gz文件 -> 改tld_meta对应项的source='zone'(及reg_mode) -> validate
"""
import os, sys, json, gzip, glob
DATA='/home/c1/domain_search_project/site5/data'
META=f'{DATA}/tld_meta.json'
REG=f'{DATA}/reg'

def load_meta(): return json.load(open(META))

def check_gz(path):
    """校验gz是合法JSON数组,返回条数"""
    try:
        with gzip.open(path,'rb') as f:
            data=json.loads(f.read())
        if not isinstance(data,list): return None,'非数组'
        return len(data),None
    except Exception as e:
        return None,str(e)[:50]

def validate():
    m=load_meta(); tlds=m['tlds']
    ok=miss=bad=0
    for t,v in tlds.items():
        p=f'{REG}/{t}.json.gz'
        if v['source']=='zone':
            if not os.path.exists(p): print(f'  缺数据: .{t} (source=zone但无文件)'); miss+=1; continue
            n,err=check_gz(p)
            if err: print(f'  损坏: .{t} {err}'); bad+=1
            else: ok+=1
    print(f'校验完成: 有效{ok} 缺{miss} 损坏{bad} | 总后缀{len(tlds)}')
    # 统计覆盖
    total_reg=sum(v.get('reg') or 0 for v in tlds.values())
    print(f'元数据已注册计数合计: {total_reg:,}')
    return bad==0 and miss==0

def add(tld,srcfile):
    if not os.path.exists(srcfile): print('源文件不存在:',srcfile); return
    m=load_meta(); tlds=m['tlds']
    # 源可以是gz(直接用)或json(压缩)
    dst=f'{REG}/{tld}.json.gz'
    src_abs=os.path.abspath(srcfile); dst_abs=os.path.abspath(dst)
    import shutil
    if srcfile.endswith('.gz'):
        if src_abs!=dst_abs: shutil.copy(srcfile,dst)
    else:
        with gzip.GzipFile(dst,'wb',mtime=0) as g:
            g.write(open(srcfile,'rb').read())
    n,err=check_gz(dst)
    if err: print('生成的数据无效:',err); return
    # 更新meta
    if tld in tlds:
        tlds[tld]['source']='zone'
        tlds[tld]['reg']=n
        tlds[tld].pop('reg_mode',None)  # 默认黑名单模式;白名单需手动设
        tlds[tld].pop('note',None)
    else:
        cf=json.load(open('/home/c1/domain_search_project/data/cf_prices.json'))
        c=cf.get(tld,{})
        tlds[tld]={'tld':tld,'reg':n,'cf_reg':c.get('registration'),'cf_renew':c.get('renewal'),'source':'zone'}
    json.dump(m,open(META,'w'),ensure_ascii=False,separators=(',',':'))
    print(f'已接入 .{tld}: {n:,} 条 -> {dst}; meta已更新')

def listing():
    m=load_meta()
    from collections import Counter
    c=Counter(v['source'] for v in m['tlds'].values())
    print('后缀数:',len(m['tlds']),dict(c))
    for t,v in sorted(m['tlds'].items()):
        p=f'{REG}/{t}.json.gz'
        sz=f'{os.path.getsize(p)//1024}KB' if os.path.exists(p) else '-'
        print(f'  .{t:6s} {v["source"]:6s} {str(v.get("reg") or "-"):>10s} {sz}')

if __name__=='__main__':
    cmd=sys.argv[1] if len(sys.argv)>1 else 'validate'
    if cmd=='validate': validate()
    elif cmd=='add': add(sys.argv[2],sys.argv[3])
    elif cmd=='list': listing()
    else: print(__doc__)
