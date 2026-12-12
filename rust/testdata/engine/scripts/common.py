import re,subprocess,csv
B=__import__("os").environ.get("CORPUS_WORK","work")+"/"
OUT=__import__("os").environ.get("CORPUS_OUT",".")+"/"
# PSL, ICANN + private sections
_rules=set();_exc=set()
for l in open(B+"downloads/psl/public_suffix_list.dat",encoding="utf-8"):
    l=l.strip()
    if not l or l.startswith("//"): continue
    (_exc if l[0]=="!" else _rules).add(l.lstrip("!"))
def suffix_len(labels):
    for i in range(len(labels)):
        cand=".".join(labels[i:])
        if cand in _exc: return len(labels)-i-1
        if cand in _rules: return len(labels)-i
        wild=".".join(["*"]+labels[i+1:])
        if i+1<len(labels) and wild in _rules: return len(labels)-i
    return 1
def reg(host):
    labels=host.lower().strip(".").split(".")
    n=suffix_len(labels)
    return ".".join(labels[-(n+1):]) if len(labels)>n else host
def host_of(url):
    m=re.match(r"^[a-z]+://(?:[^/@]*@)?([^/:?#]+)",url,re.I)
    return m.group(1).lower() if m else ""
phish=set(l.strip().lower() for l in open(B+"downloads/feed_phishdb/phishing-domains-ACTIVE.txt",errors="ignore"))
def in_feed(host):
    h=host.lower()
    return h in phish or reg(h) in phish
UA="Mozilla/5.0 (X11; Linux x86_64)"
def probe(url,t=8):
    p=subprocess.run(["curl","-s","-L","--max-redirs","5","-o","/dev/null","-m",str(t),"-A",UA,"-w","%{http_code} %{url_effective}",url],capture_output=True,text=True)
    o=p.stdout.split(" ",1); 
    try: c=int(o[0])
    except: c=0
    return c,(o[1] if len(o)>1 else "")
def lev(a,b):
    if abs(len(a)-len(b))>2: return 9
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1): cur.append(min(prev[j]+1,cur[-1]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]
def wd(path):
    out=[]
    for l in open(path,encoding="utf-8").read().splitlines()[1:]:
        a=l.split("\t")
        if len(a)<3: continue
        item=a[0].strip("<>").rsplit("/",1)[-1]; site=a[2].strip().strip('<>"')
        label=a[1].strip().rsplit('"@',1)[0].strip('"')
        out.append((item,label,site))
    return out
