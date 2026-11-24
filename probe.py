import urllib.request,http.cookiejar,time
cj=http.cookiejar.CookieJar()
def op(ua):
    o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    o.addheaders=[("User-Agent",ua),("Accept","text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),("Accept-Language","en-US,en;q=0.9")]
    return o
CURL="curl/8.5.0"; CH="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
def g(u,ua,ref=None):
    o=op(ua); r=urllib.request.Request(u)
    if ref: r.add_header("Referer",ref)
    try:
        x=o.open(r,timeout=25); b=x.read(); print("OK",x.status,len(b),u[:60]); return b
    except urllib.error.HTTPError as e:
        b=e.read(); print("ERR",e.code,len(b),u[:60]); return b
    except Exception as e:
        print("EXC",repr(e)[:80],u[:60]); return b""
print("-- root"); g("https://github.com/",CURL)
print("-- pr curl+ref"); g("https://github.com/password_reset",CURL,"https://github.com/")
print("-- pr chrome+ref"); b=g("https://github.com/password_reset",CH,"https://github.com/")
print("HAS",b'email_field' in b)
print("-- login chrome"); b2=g("https://github.com/login",CH,"https://github.com/")
print("HAS2",b'login_field' in b2)
