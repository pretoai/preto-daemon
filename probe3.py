import urllib.request,http.cookiejar
cj=http.cookiejar.CookieJar()
def op():
    o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    o.addheaders=[("User-Agent","Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"),("Accept","text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),("Accept-Language","en-US,en;q=0.9")]
    return o
def g(u,hdr=None):
    r=urllib.request.Request(u)
    for k,v in (hdr or {}).items(): r.add_header(k,v)
    try:
        x=op().open(r,timeout=20); b=x.read(); print("OK",x.status,len(b),u[:70],b'email_field' in b); return b
    except urllib.error.HTTPError as e: print("ERR",e.code,u[:70]); return b""
g("https://github.com/login")
g("https://github.com/login",{"Sec-Fetch-Mode":"navigate","Sec-Fetch-Dest":"document","Sec-Fetch-Site":"none","Sec-Fetch-User":"?1","Upgrade-Insecure-Requests":"1"})
g("https://github.com/password_reset",{"Sec-Fetch-Mode":"navigate","Sec-Fetch-Dest":"document","Sec-Fetch-Site":"same-origin","Sec-Fetch-User":"?1","Upgrade-Insecure-Requests":"1","Referer":"https://github.com/login"})
g("https://github.com/password_reset?return_to=%2Flogin",{"Sec-Fetch-Mode":"navigate","Sec-Fetch-Dest":"document","Referer":"https://github.com/login"})
print("COOK",[c.name for c in cj])
