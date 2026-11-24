import urllib.request,http.cookiejar
cj=http.cookiejar.CookieJar()
o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
o.addheaders=[("User-Agent","curl/8.5.0"),("Accept","text/html")]
def g(u):
    try:
        x=o.open(u,timeout=20); b=x.read(); print("OK",x.status,len(b),u); return b
    except urllib.error.HTTPError as e:
        print("ERR",e.code,u); return b""
for u in ["https://github.com/password_reset/","https://github.com/users/password/new","https://github.com/forgot_password","https://github.com/account/password_reset","https://github.com/sessions/new","https://github.com/login/device"]:
    b=g(u); print("  has_email", b'email_field' in b, "has_login", b'login_field' in b)
