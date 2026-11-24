import time,json
TOK="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpYXQiOjE3OTU0OTg4OTYsInJvbGVzIjpbIlJPTEVfVVNFUiJdLCJhZGRyZXNzIjoiam9ob24tMGQ3N3l2ODhAZXVwbG9hZGluZy5jb20iLCJpZCI6IjZiMDUyMzYzYTdjYzRiZjRiZjAzOTZiYSIsIm1lcmN1cmUiOnsic3Vic2NyaWJlIjpbIi9hY2NvdW50cy82YjA1MjM2M2E3Y2M0YmY0YmYwMzk2YmEiXX19.hXfvduCSpKk_OIMhJpaDWYauZoVM5RM9vvkpsME5EPaHBJYHZJV6rEcrrLS2J2aCKieqHt8YNXV58tevvybkpg"
def run(page):
    b=page.context.browser
    ctx=b.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",locale="en-US",timezone_id="America/Toronto",viewport={"width":1366,"height":768})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});window.chrome={runtime:{}};")
    pg=ctx.new_page()
    r=pg.goto("https://github.com/password_reset",wait_until="domcontentloaded",timeout=45000)
    print("STATUS",r.status,pg.title(),pg.url)
    try:
        pg.wait_for_selector("#email_field",timeout=25000)
        print("FORM READY")
    except Exception as e:
        print("NOFORM",repr(e)[:80]); print("BODY",pg.content()[:300].replace("\n"," "))
        print("URLNOW",pg.url)
    print("TITLE",pg.title())
    try: print("TXT",pg.inner_text("body")[:200].replace("\n"," | "))
    except Exception as e: print("txt",e)
