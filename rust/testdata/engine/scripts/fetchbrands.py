import subprocess,re,sys,json
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from cands import rows
from concurrent.futures import ThreadPoolExecutor
D=__import__("os").environ.get("CORPUS_WORK","work")+"/downloads/brandpages/"
def f(r):
    d=r[2]
    out=D+d+".html"
    p=subprocess.run(["curl","-sL","-m","20","--max-filesize","3000000","-A","Mozilla/5.0 (X11; Linux x86_64)","-o",out,"-w","%{http_code} %{url_effective}","https://"+d+"/"],capture_output=True,text=True)
    t=""
    try:
        h=open(out,errors="ignore").read()
        m=re.search(r"<title[^>]*>(.*?)</title>",h,re.S|re.I); t=(m.group(1).strip()[:80] if m else "")
        t=re.sub(r"\s+"," ",t)
    except Exception: pass
    return r[0],d,p.stdout.strip(),t
with ThreadPoolExecutor(12) as ex:
    for x in ex.map(f,rows): print("\t".join(x))
