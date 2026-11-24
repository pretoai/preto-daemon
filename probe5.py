import socket,threading,time,os,json,urllib.request
print('MARIA')
res={}
def p(port):
    t=time.time(); s=socket.socket(); s.settimeout(20)
    try:
        s.connect(('4.205.35.122',port)); res[port]=('OPEN',round(time.time()-t,2))
    except Exception as e: res[port]=('FAIL',round(time.time()-t,2),repr(e)[:60])
    s.close()
th=[threading.Thread(target=p,args=(x,)) for x in (8080,443,55000,22)]
[t.start() for t in th]; [t.join() for t in th]
for k in sorted(res): print('PORT',k,res[k])
print('HTTP',os.popen("curl -s -m 90 -D - -o /dev/null -w 'code=%{http_code} t=%{time_total}' http://4.205.35.122:8080/login 2>&1").read().replace('\n',' | ')[:600])
print('TLS',os.popen("curl -skv -m 60 -o /dev/null https://4.205.35.122/ 2>&1 | tail -8").read().replace('\n',' | ')[:700])
print('GH',os.popen("curl -s -m 30 -o /dev/null -w 'code=%{http_code}' -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36' https://github.com/login 2>&1").read())
print('END')
