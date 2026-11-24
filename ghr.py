import json,re,time,urllib.request,random,string
TOK='eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpYXQiOjE3OTU0OTg4OTYsInJvbGVzIjpbIlJPTEVfVVNFUiJdLCJhZGRyZXNzIjoiam9ob24tMGQ3N3l2ODhAZXVwbG9hZGluZy5jb20iLCJpZCI6IjZiMDUyMzYzYTdjYzRiZjRiZjAzOTZiYSIsIm1lcmN1cmUiOnsic3Vic2NyaWJlIjpbIi9hY2NvdW50cy82YjA1MjM2M2E3Y2M0YmY0YmYwMzk2YmEiXX19.hXfvduCSpKk_OIMhJpaDWYauZoVM5RM9vvkpsME5EPaHBJYHZJV6rEcrrLS2J2aCKieqHt8YNXV58tevvybkpg'
def mail():
    r=urllib.request.Request("https://api.mail.tm/messages",headers={"Authorization":"Bearer "+TOK})
    return json.load(urllib.request.urlopen(r,timeout=20))
from playwright.sync_api import sync_playwright
pw="Mar1a-"+''.join(random.choices(string.ascii_letters+string.digits,k=16))
print("NEWPW",pw)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=["--no-sandbox"])
    ctx=b.new_context(user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",viewport={"width":1280,"height":900})
    pg=ctx.new_page()
    r=pg.goto("https://github.com/password_reset",wait_until="domcontentloaded",timeout=45000)
    print("STATUS",r.status,pg.title())
    print("BODY",pg.inner_text("body")[:250].replace("\n"," | "))
    pg.fill("#email_field","johon-0d77yv88@euploading.com")
    pg.click("button[type=submit]")
    time.sleep(4)
    print("AFTER",pg.url,pg.inner_text("body")[:250].replace("\n"," | "))
    link=None
    for i in range(24):
        try:
            d=mail()
            for m in d.get("hydra:member",[]):
                if "github" in m["from"]["address"]:
                    mid=m["id"]
                    mr=urllib.request.Request("https://api.mail.tm/messages/"+mid,headers={"Authorization":"Bearer "+TOK})
                    msg=json.load(urllib.request.urlopen(mr,timeout=20))
                    t=(msg.get("text") or "")+"\n"+"\n".join(msg.get("html") or [])
                    print("MAIL",m["subject"])
                    mm=re.findall(r"https://github\.com/[^\s\"'<>)]+",t)
                    for u in mm:
                        if "reset" in u: link=u
                    if link: break
            if link: break
        except Exception as e: print("mailerr",e)
        time.sleep(5)
    print("LINK",link)
    if link:
        r=pg.goto(link,wait_until="domcontentloaded",timeout=45000)
        print("RST",r.status,pg.url,pg.title())
        print("RBODY",pg.inner_text("body")[:250].replace("\n"," | "))
        for sel in ["#password","input[name=password]"]:
            try: pg.fill(sel,pw); break
            except Exception: pass
        for sel in ["#password_confirmation","input[name=password_confirmation]"]:
            try: pg.fill(sel,pw); break
            except Exception: pass
        try: pg.click("button[type=submit]")
        except Exception as e: print("sub",e)
        time.sleep(7)
        print("DONE",pg.url,pg.title())
        print("DBODY",pg.inner_text("body")[:400].replace("\n"," | "))
        print("COOKIES",len(ctx.cookies()))
    else:
        print("NOLINK")
    b.close()
