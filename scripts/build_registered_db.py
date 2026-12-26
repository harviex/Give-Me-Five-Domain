#!/usr/bin/env python3
"""从所有 zone 建"已注册域名库"——页面用它实时判定任意域名能否注册.
输出: registered.json (后缀->已注册二级域名列表) + 统计.
"""
import gzip, glob, os, json, time
ZDIR='/home/c1/zonefiles'
OUT='/home/c1/domain_search_project/data'

def main():
    files=sorted(glob.glob(ZDIR+'/*.txt.gz'))
    result={}
    grand=0
    for i,p in enumerate(files,1):
        tld=os.path.basename(p).replace('.txt.gz','')
        suffix=('.'+tld+'.').encode()
        names=set()
        t=time.time()
        try:
            with gzip.open(p,'rb') as f:
                for line in f:
                    # 类型大小写不敏感(有的zone用NS大写/in小写),统一转小写判断
                    low=line.lower()
                    if b'\tin\tns\t' not in low and b'\tin\tsoa\t' not in low and b'\tin\tnsec\t' not in low:
                        continue
                    if b'\t' not in line: continue
                    name=line.split(b'\t',1)[0]
                    if name.endswith(suffix):
                        label=name[:-len(suffix)]
                        if label and b'.' not in label:
                            names.add(label.decode('ascii','ignore'))
        except Exception as e:
            print(f'[{i}] ERR {tld} {e}',flush=True); continue
        result[tld]=sorted(names)
        grand+=len(names)
        print(f'[{i}/{len(files)}] {tld}: {len(names)} 已注册 ({time.time()-t:.0f}s)',flush=True)
    # 保存: 每个后缀单独文件(前端按需加载) + 总索引
    os.makedirs(OUT+'/reg',exist_ok=True)
    for tld,names in result.items():
        with open(f'{OUT}/reg/{tld}.json','w') as f:
            json.dump(names,f,separators=(',',':'))
    meta={t:len(v) for t,v in result.items()}
    json.dump({'total':grand,'by_tld':meta},open(f'{OUT}/reg_meta.json','w'))
    print(f'DONE total={grand} tlds={len(result)}',flush=True)

if __name__=='__main__': main()
