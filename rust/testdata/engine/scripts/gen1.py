# Phase 1: gather candidates per group and probe live ones. Writes cands.json
import sys,json,re,csv,glob,os,html
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from common import *
from concurrent.futures import ThreadPoolExecutor
def pmap(f,xs,n=40):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(f,xs))
# ---------- load data
seed=[r for r in csv.reader((l for l in open(OUT+"brands-seed.tsv",encoding="utf-8") if not l.startswith("#")),delimiter="\t")][1:]
seed_dom={r[3]:r for r in seed if r[3]!="TBD"}
tokens=set()
for r in seed:
    for t in r[4].split(","): tokens.add(t)
maj=[]
with open(B+"downloads/majestic/majestic_million.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f): maj.append((int(r["GlobalRank"]),r["Domain"],r["TLD"]))
def wd(path):
    out=[]
    for l in open(path,encoding="utf-8").read().splitlines()[1:]:
        a=l.split("\t")
        if len(a)<3: continue
        item=a[0].strip("<>").rsplit("/",1)[-1]; site=a[2].strip().strip('<>"')
        label=a[1].strip().strip('"').split('"@')[0].strip('"')
        out.append((item,label,site))
    return out
wdid=wd(B+"downloads/wd_id/id.tsv")
BAD=re.compile(r"porn|xxx|xvideo|xnxx|sex|adult|casino|bet|judi|togel|slot|bokep|escort|hentai|gambl|poker|nude|torrent|crack|warez|pirate|rule34|erotic|spin|jackpot|automat|lotto|vegas|lotter|kasino|viagra|maxwin|gacor|zeus|cheat|hack|keygen|nulled|win88|toto",re.I)
ID_SUFFIX={"id","co.id","ac.id","go.id","sch.id","or.id","web.id","my.id","mil.id","net.id","desa.id","biz.id","ponpes.id"}
cands=[]  # dicts
def add(group,url,why,source,**kw):
    h=host_of(url)
    if not h or in_feed(h): return
    cands.append(dict(group=group,input=url,host=h,why=why,source=source,**kw))
# ---------- 1 brand_real
def clean(u):
    u=u.replace("\\/","/"); u=html.unescape(u)
    u=re.split(r"[?#]",u)[0]
    return u
pat=re.compile(r"https?:(?:\\?/){2}[a-z0-9.-]+(?:\\?/[A-Za-z0-9/._~%-]*)?",re.I)
doms=list(seed_dom)
per={}
files=glob.glob(B+"downloads/brandpages/*.html")+glob.glob(B+"downloads/b5/*.html")
for fn in files:
    pagedom=os.path.basename(fn)[:-5]
    txt=open(fn,errors="ignore").read()
    for m in pat.findall(txt):
        u=clean(m); h=host_of(u).strip(".")
        if not re.fullmatch(r"[a-z0-9.-]+",h): continue
        d=next((x for x in doms if h==x or h.endswith("."+x)),None)
        if not d: continue
        if re.search(r"\.(js|css|png|jpe?g|svg|gif|woff2?|ico|json|xml|webp|pdf|mp4|ttf)$",u,re.I): continue
        if len(u)>90: continue
        if not u.endswith("/") and u.count("/")==2: u+="/"
        per.setdefault(d,{}).setdefault(u,pagedom)
for d,us in per.items():
    items=list(us.items())
    items.sort(key=lambda kv:(0 if re.search(r"login|masuk|signin|ibank|internet|banking|akun|account",kv[0],re.I) else 1, kv[0].count("/"), len(kv[0])))
    seenh=set();pick=[]
    for u,p in items:
        h=host_of(u)
        if h in seenh and len(pick)>=2 and not re.search(r"login|masuk|signin|ibank",u,re.I): continue
        seenh.add(h); pick.append((u,p))
        if len(pick)>=5: break
    for u,p in pick:
        add("brand_real",u,"real page or subdomain on the brand's own domain "+d+("; login or account page" if re.search(r"login|masuk|signin|ibank|akun|account",u,re.I) else "; subdomain or deep path under a protected brand"),f"link found on https://{p}/ fetched 2026-11-29; domain {d} from brands-seed.tsv {seed_dom[d][0]}")
for d,r in seed_dom.items():
    add("brand_real","https://"+d+"/","protected brand's registrable domain itself; must never be flagged as a lookalike of itself",f"brands-seed.tsv {r[0]} ({r[1]})")
    add("brand_real","https://www."+d+"/","www host of a protected brand domain",f"brands-seed.tsv {r[0]} ({r[1]})") if r[7]=="high" or True else None
# ---------- near neighbours
pool={}
for item,label,site in wdid:
    h=host_of(site)
    if not h or re.fullmatch(r"[\d.]+",h): continue
    rd=reg(h)
    if rd==h and False: pass
    sfx=rd.split(".",1)[1] if "." in rd else ""
    if sfx not in ID_SUFFIX: continue
    pool.setdefault(rd,(item,label))
for d,r in seed_dom.items():
    if d.split(".",1)[1] in ID_SUFFIX and d.count(".")==2: pool[d]=("seed:"+r[0],r[1])
bysfx={}
for d,v in pool.items(): bysfx.setdefault(d.split(".",1)[1],[]).append(d)
pairs=[]
for sfx,ds in bysfx.items():
    ds=[d for d in ds if len(d.split(".")[0])>=3 and not BAD.search(d)]
    byl={}
    for d in ds: byl.setdefault(d.split(".")[0][:2],[]).append(d)
    for i,a in enumerate(ds):
        la=a.split(".")[0]
        for b in ds[i+1:]:
            lb=b.split(".")[0]
            if abs(len(la)-len(lb))>2: continue
            k=lev(la,lb); lim=1 if min(len(la),len(lb))<=5 else 2
            if k and k<=lim: pairs.append((k,a,b,"edit"))
    # shared hyphen token
    tk={}
    for d in ds:
        for t in d.split(".")[0].split("-"):
            if len(t)>=4 and "-" in d.split(".")[0]: tk.setdefault(t,[]).append(d)
    for t,l in tk.items():
        if 2<=len(l)<=4:
            for i,a in enumerate(l):
                for b in l[i+1:]: pairs.append((3,a,b,"token:"+t))
pairs.sort(key=lambda p:(p[0],p[1]))
print("near pairs raw",len(pairs),file=sys.stderr)
# prefer pairs involving seed first, then take up to 260 pairs for probing
sp=[p for p in pairs if p[1] in seed_dom or p[2] in seed_dom]
op=[p for p in pairs if p not in sp]
sel=sp+op[:330]
json.dump(dict(sel=sel),open(B+"near_raw.json","w"))
# ---------- token inside word (Majestic top 400k + wdid)
TOK=["dana","tri","xl","pos","jago","mega","permata","grab","axis","lion","ninja","kai","ovo","bri","bni","bca","btn","bsi","pln","ojk","jne","tiket","raya","allo","blu","neo","octo","bima","cimb","uob","hsbc","telkom","gojek","shopee","lazada"]
SCW=("login","promo","hadiah","undian","klaim","verif","bank","pay","secure","online","info","official","resmi","akun","account","bonus","gratis","claim","wallet")
tokc={}
src=[(rk,d) for rk,d,t in maj[:60000] if "." in d and not d.startswith("xn--")]
for rk,d in src:
    l=d.split(".")[0]
    if BAD.search(d) or d in seed_dom: continue
    parts=re.split(r"[-0-9]+",l)
    for t in TOK:
        if t in l and t not in parts and len(l)>len(t)+2:
            if any(l==t+w or l==w+t for w in SCW) or any(p.startswith(t) and p[len(t):] in SCW for p in parts) or any(p.endswith(t) and p[:-len(t)] in SCW for p in parts): continue
            tokc.setdefault(t,[]).append((rk,d))
tsel=[]
for t,l in tokc.items():
    l.sort()
    # prefer longer words containing token in the middle or end for variety
    tsel+= [(t,rk,d) for rk,d in l[:5]]
json.dump(dict(tsel=tsel),open(B+"tok_raw.json","w"))
# ---------- id_popular
idm=[(rk,d,t) for rk,d,t in maj if t in ID_SUFFIX and not BAD.search(d)]
json.dump(dict(idm=idm[:1200]),open(B+"idm_raw.json","w"))
# wikidata gov/ac/sch
wsel={}
for item,label,site in wdid:
    h=host_of(site)
    if not h or re.fullmatch(r"[\d.]+",h) or BAD.search(h): continue
    rd=reg(h)
    sfx=rd.split(".",1)[1] if "." in rd else ""
    if sfx in ("go.id","ac.id","sch.id","co.id","or.id","web.id") and site.startswith("http"):
        wsel.setdefault(sfx,[]).append((item,label,site))
json.dump(wsel,open(B+"wdsel_raw.json","w"))
print({k:len(v) for k,v in wsel.items()},file=sys.stderr)
json.dump(cands,open(B+"cands_brand.json","w"))
print("brand_real cands",len(cands),file=sys.stderr)
