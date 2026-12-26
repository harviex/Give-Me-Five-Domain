#!/usr/bin/env python3
"""从 zone 文件提取已注册域名集合. zone里出现的=已注册, 全空间 - 已注册 = 可注册."""
import gzip, re, sys
def registered_from_zone(path, length=3, tld='xxx'):
    reg=set()
    pat=re.compile(rb'^([a-z0-9-]+)\.'+tld.encode()+rb'\.\s')
    with gzip.open(path,'rb') as f:
        for line in f:
            m=pat.match(line)
            if m:
                name=m.group(1)
                if length is None or len(name)==length:
                    reg.add(name.decode())
    return reg
if __name__=='__main__':
    path=sys.argv[1]; tld=sys.argv[2]; length=int(sys.argv[3]) if len(sys.argv)>3 else 3
    reg=registered_from_zone(path,length,tld)
    total=26**length
    print(f'{tld} {length}位: zone已注册={len(reg)} 全空间={total} 理论可注册={total-len(reg)} 注册率={len(reg)/total*100:.1f}%')
    print('样例已注册:',sorted(reg)[:10])
