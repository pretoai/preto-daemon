import json,re,time,urllib.request,random,string
TOK="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpYXQiOjE3OTU0OTg4OTYsInJvbGVzIjpbIlJPTEVfVVNFUiJdLCJhZGRyZXNzIjoiam9ob24tMGQ3N3l2ODhAZXVwbG9hZGluZy5jb20iLCJpZCI6IjZiMDUyMzYzYTdjYzRiZjRiZjAzOTZiYSIsIm1lcmN1cmUiOnsic3Vic2NyaWJlIjpbIi9hY2NvdW50cy82YjA1MjM2M2E3Y2M0YmY0YmYwMzk2YmEiXX19.hXfvduCSpKk_OIMhJpaDWYauZoVM5RM9vvkpsME5EPaHBJYHZJV6rEcrrLS2J2aCKieqHt8YNXV58tevvybkpg"
def mail():
    r=urllib.request.Request("https://api.mail.tm/messages",headers={"Authorization":"Bearer "+TOK})
    return json.load(urllib.request.urlopen(r,timeout=20))
pw="Mar1a-"+''.join(random.choices(string.ascii_letters+string.digits,k=16))
print("NEWPW",pw)
def run(page):
    r=page.goto("https://github.com/password_reset",wait_until="domcontentloaded",timeout=45000)
    print("STATUS",r.status,page.title())
    print("BODY",page.inner_text("body")[:250].replace("\n"," | "))
    page.fill("#email_field","johon-0d77yv88@euploading.com")
    page.click("button[type=submit]")
    time.sleep(4)
    print("AFTER",page.url,page.inner_text("body")[:250].replace("\n"," | "))
    link=None
    for i in range(20):
        try:
            d=mail()
            for m in d.get("hydra:member",[]):
                if "github" in m["from"]["address"]:
                    mr=urllib.request.Request("https://api.mail.tm/messages/"+m["id"],headers={"Authorization":"Bearer "+TOK})
                    msg=json.load(urllib.request.urlopen(mr,timeout=20))
                    t=(msg.get("text") or "")+"\n"+"\n".join(msg.get("html") or [])
                    print("MAIL",m["subject"])
                    for u in re.findall(r"https://github\.com/[^\s\"'<>)]+",t):
                        if "reset" in u: link=u
                    if link: break
            if link: break
        except Exception as e: print("mailerr",e)
        time.sleep(5)
    print("LINK",link)
    if not link:
        print("NOLINK"); return
    r=page.goto(link,wait_until="domcontentloaded",timeout=45000)
    print("RST",r.status,page.url,page.title())
    print("RBODY",page.inner_text("body")[:250].replace("\n"," | "))
    for sel in ["#password","input[name=password]"]:
        try: page.fill(sel,pw); break
        except Exception: pass
    for sel in ["#password_confirmation","input[name=password_confirmation]"]:
        try: page.fill(sel,pw); break
        except Exception: pass
    try: page.click("button[type=submit]")
    except Exception as e: print("sub",e)
    time.sleep(7)
    print("DONE",page.url,page.title())
    print("DBODY",page.inner_text("body")[:400].replace("\n"," | "))
    print("COOKIES",len(page.context.cookies()))
