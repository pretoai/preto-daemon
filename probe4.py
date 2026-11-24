import urllib.request,urllib.parse,http.cookiejar,re
cj=http.cookiejar.CookieJar()
o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
o.addheaders=[("User-Agent","Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"),("Accept","text/html"),("Accept-Language","en-US")]
h=o.open("https://github.com/login",timeout=20).read().decode()
m=re.search(r'name="authenticity_token" value="([^"]+)"',h)
print("tok",bool(m))
b=urllib.parse.urlencode({"authenticity_token":m.group(1) if m else "","email":"johon-0d77yv88@euploading.com"}).encode()
for u in ["https://github.com/password_reset","https://github.com/password_reset?return_to=%2Flogin"]:
    try:
        x=o.open(urllib.request.Request(u,data=b),timeout=20); t=x.read().decode(); print("POST OK",x.status,u,x.geturl()); print(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t))[:200])
    except urllib.error.HTTPError as e:
        t=e.read().decode(); print("POST ERR",e.code,u,len(t)); print(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t))[:150])
