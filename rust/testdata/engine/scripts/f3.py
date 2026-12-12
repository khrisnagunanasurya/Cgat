import subprocess,re
from concurrent.futures import ThreadPoolExecutor
D=__import__("os").environ.get("CORPUS_WORK","work")+"/downloads/b5/"
L="""bankraya.co.id|raya
bankntt.co.id|ntt
bankkalsel.co.id|kalsel
www.banklampung.co.id|lampung
bankkalbar.co.id|kalbar
www.bankbanten.co.id|banten
bankjambi.co.id|jambi
kemendagri.go.id|dalam negeri
dukcapil.kemendagri.go.id|dukcapil
imigrasi.go.id|imigrasi
www.bkn.go.id|kepegawaian
sscasn.bkn.go.id|sscasn
kemnaker.go.id|ketenagakerjaan
kemenag.go.id|agama
kemlu.go.id|luar negeri
beacukai.go.id|bea
www.byu.id|by.u
www.telkom.co.id|telkom
www.kemendikdasmen.go.id|pendidikan
www.cgv.id|cgv
www.tix.id|tix
www.bpdbali.co.id|bali
www.bi.go.id/id|bank indonesia
www.pln.co.id/main|pln"""
def f(l):
    d,tok=l.split("|"); fn=D+re.sub(r"\W","_",d)+".html"
    p=subprocess.run(["curl","-sL","-m","30","-A","Mozilla/5.0 (X11; Linux x86_64)","-o",fn,"-w","%{http_code} %{url_effective}","https://"+d+"/"] if "/" not in d else ["curl","-sL","-m","30","-A","Mozilla/5.0 (X11; Linux x86_64)","-o",fn,"-w","%{http_code} %{url_effective}","https://"+d],capture_output=True,text=True)
    h=open(fn,errors="ignore").read(); m=re.search(r"<title[^>]*>(.*?)</title>",h,re.S|re.I)
    return d,p.stdout.strip(),re.sub(r"\s+"," ",m.group(1).strip())[:70] if m else "",str(tok in h.lower())
with ThreadPoolExecutor(12) as ex:
    for x in ex.map(f,L.splitlines()): print("\t".join(x))
