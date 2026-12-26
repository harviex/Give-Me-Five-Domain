#!/usr/bin/env python3
"""ICANN CZDS API 认证 - 凭据从加密文件读,只输出 token 到文件,不进对话."""
import subprocess, json, urllib.request, ssl, sys, os

def cred(mode):
    return subprocess.check_output(
        ['/usr/bin/python3','/home/c1/.hermes/credentials/icann_cred.py',mode]
    ).decode().strip()

def main():
    u=cred('username'); p=cred('password')
    body=json.dumps({'username':u,'password':p}).encode()
    req=urllib.request.Request(
        'https://account-api.icann.org/api/authenticate',
        data=body,
        headers={'Content-Type':'application/json','Accept':'application/json'},
        method='POST')
    ctx=ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
            data=json.loads(r.read())
        tok=data.get('accessToken') or data.get('access_token') or data.get('token')
        if tok:
            tf='/home/c1/domain_search_project/data/.icann_token'
            open(tf,'w').write(tok); os.chmod(tf,0o600)
            print('AUTH OK, token len=',len(tok),'saved to',tf)
        else:
            print('AUTH no token in response:', list(data.keys()))
    except urllib.error.HTTPError as e:
        print('AUTH HTTP',e.code, e.read()[:200])
    except Exception as e:
        print('AUTH ERR',type(e).__name__,str(e)[:200])

if __name__=='__main__': main()
