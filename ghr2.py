import json,re,time,random,string,http.cookiejar,urllib.request,urllib.parse
TOK="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpYXQiOjE3OTU0OTg4OTYsInJvbGVzIjpbIlJPTEVfVVNFUiJdLCJhZGRyZXNzIjoiam9ob24tMGQ3N3l2ODhAZXVwbG9hZGluZy5jb20iLCJpZCI6IjZiMDUyMzYzYTdjYzRiZjRiZjAzOTZiYSIsIm1lcmN1cmUiOnsic3Vic2NyaWJlIjpbIi9hY2NvdW50cy82YjA1MjM2M2E3Y2M0YmY0YmYwMzk2YmEiXX19.hXfvduCSpKk_OIMhJpaDWYauZoVM5RM9vvkpsME5EPaHBJYHZJV6rEcrrLS2J2aCKieqHt8YNXV58tevvybkpg"
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","curl/8.5.0"),("Accept","text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),("Accept-Language","en-US,en;q=0.9")]
pw="Mar1a-"+''.join(random.choices(string.ascii_letters+string.digits,k=16))
print("NEWPW",pw)
def get(u):
    try:
        r=op.open(u,timeout=25)
    except urllib.error.HTTPError as e:
        b=e.read().decode("utf-8","replace"); print("ERR",e.code,len(b),b[:160].replace("\n"," ")); raise
     b=r.read().decode("utf-8","replace"); print("GET",r.status,len(b),u[:70]); return b
def post(u,d):
    b=urllib.parse.urlencode(d).encode()
    r=op.open(urllib.request.Request(u,data=b),timeout=25); t=r.read().decode("utf-8","replace"); print("POST",r.status,len(t),u[:70],r.geturl()[:80]); return t
print("WARM");get("https://github.com/")
print("COOKIES",[c.name for c in cj])
h=get("https://github.com/password_reset")
m=re.search(r'name="authenticity_token" value="([^"]+)"',h)
print("TOKEN",bool(m))
h=post("https://github.com/password_reset",{"authenticity_token":m.group(1) if m else "","email":"johon-0d77yv88@euploading.com"})
print("PBODY",re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",h))[:200])
link=None
for i in range(24):
    try:
        r=urllib.request.Request("https://api.mail.tm/messages",headers={"Authorization":"Bearer "+TOK})
        d=json.load(urllib.request.urlopen(r,timeout=20))
        for mm in d.get("hydra:member",[]):
            if "github" in mm["from"]["address"]:
                mr=urllib.request.Request("https://api.mail.tm/messages/"+mm["id"],headers={"Authorization":"Bearer "+TOK})
                msg=json.load(urllib.request.urlopen(mr,timeout=20))
                t=(msg.get("text") or "")+"\n"+"\n".join(msg.get("html") or [])
                print("MAIL",mm["subject"])
                for u in re.findall(r"https://github\.com/[^\s\"'<>)]+",t):
                    if "reset" in u: link=u
                if link: break
        if link: break
    except Exception as e: print("mailerr",e)
    time.sleep(5)
print("LINK",link)
if not link: print("NOLINK"); raise SystemExit
h=get(link)
print("RLEN",len(h))
m=re.search(r'name="authenticity_token" value="([^"]+)"',h)
print("RTOKEN",bool(m))
h=post("https://github.com/password_reset/"+link.split("/password_reset/")[-1].split("?")[0] if "/password_reset/" in link else "https://github.com/password_reset",{"authenticity_token":m.group(1) if m else "","password":pw,"password_confirmation":pw})
print("DBODY",re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",h))[:250])
print("URL",op.open("https://github.com/",timeout=25).geturl())
