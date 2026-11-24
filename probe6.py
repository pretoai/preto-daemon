import urllib.request, urllib.parse, http.cookiejar, json, base64, re, os
print('MARIA')
B="http://4.205.35.122:8080"
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","curl/8.5.0")]
def get(u,hdr={}):
    try:
        x=op.open(urllib.request.Request(u,headers=hdr),timeout=45); return x.status,x.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
def post(u,d,hdr={}):
    r=urllib.request.Request(u,data=urllib.parse.urlencode(d).encode(),headers=hdr)
    try:
        x=op.open(r,timeout=90); return x.status,x.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
s,b=get(B+"/crumbIssuer/api/json"); print("CRUMB",s,b[:80])
crumb=None
try: crumb=json.loads(b).get("crumb")
except Exception: pass
hdr={"Jenkins-Crumb":crumb} if crumb else {}
s,b=post(B+"/j_acegi_security_check",{"j_username":"admin","j_password":"4ef2b65c60aa43a29a5f72e2269f4b83","from":"/","Submit":"log in"},hdr)
print("LOGIN",s,b[:150])
s,b=get(B+"/whoAmI/api/json"); print("WHOAMI",s,b[:250])
s,b=get(B+"/api/json?tree=jobs[name]"); print("JOBS",s,b[:400])
print('END')
