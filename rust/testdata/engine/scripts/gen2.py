import sys,json,re,csv,os,html,unicodedata,random,collections
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from common import *
from concurrent.futures import ThreadPoolExecutor
random.seed(7)
cache={}
def P(u):
    if u not in cache: cache[u]=probe(u,8)
    return cache[u]
def pmap(f,xs,n=40):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(f,xs))
seed=[r for r in csv.reader((l for l in open(OUT+"brands-seed.tsv",encoding="utf-8") if not l.startswith("#")),delimiter="\t")][1:]
seed_dom={r[3]:r for r in seed if r[3]!="TBD"}
tokens=set(t for r in seed for t in r[4].split(","))
BAD=re.compile(r"porn|xxx|xvideo|xnxx|sex|adult|casino|bet|judi|togel|slot|bokep|escort|hentai|gambl|poker|nude|torrent|crack|warez|pirate|rule34|erotic|spin|jackpot|automat|lotto|vegas|lotter|kasino|viagra|maxwin|gacor|zeus|cheat|hack|keygen|nulled|win88|toto",re.I)
maj=[]
with open(B+"downloads/majestic/majestic_million.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f): maj.append((int(r["GlobalRank"]),r["Domain"],r["TLD"]))
majrank={d:rk for rk,d,t in maj}
MAJ="Majestic Million 2026-11-29 (CC BY 3.0) global rank "
SHORT={"bit.ly","goo.gl","t.co","youtu.be","wa.me","t.me","forms.gle","tinyurl.com","is.gd","s.id","cutt.ly","rb.gy","shorturl.at","t.ly","ow.ly","buff.ly","lnkd.in","fb.me","amzn.to","g.co","goo.gle","lin.ee"}
rows=[]
def row(group,url,why,source):
    h=host_of(url)
    if in_feed(h) or reg(h) in SHORT or h in SHORT: return
    rows.append(dict(group=group,input=url,host=h,why=why,source=source))
def okurl(d):
    for u in ("https://"+d+"/","https://www."+d+"/"):
        c,fu=P(u)
        if c>0: return u
    return None
# --- brand_real
bc=json.load(open(B+"cands_brand.json"))
wwwrows=[c for c in bc if c["why"].startswith("www host")]
okw={c["input"] for c,r in zip(wwwrows,pmap(lambda c:P(c["input"])[0],wwwrows)) if r>0}
for c in bc:
    if c["why"].startswith("www host") and c["input"] not in okw: continue
    rows.append(c)
# --- near neighbours
sel=json.load(open(B+"near_raw.json"))["sel"]
wdid=wd(B+"downloads/wd_id/id.tsv")
info={}
for item,label,site in wdid:
    h=host_of(site)
    if h: info.setdefault(reg(h),(item,label))
for d,r in seed_dom.items(): info[d]=("seed",r[1])
quota={"co.id":30,"ac.id":26,"go.id":22,"or.id":8,"sch.id":8,"web.id":2,"id":6}
sp=[p for p in sel if p[1] in seed_dom or p[2] in seed_dom]
op=[p for p in sel if p not in sp]
random.shuffle(op)
cand_pairs=sp+op
def srcof(d):
    it,lab=info.get(d,("?",""))
    return ("brands-seed.tsv "+seed_dom[d][0]) if it=="seed" else f"Wikidata {it} ({lab}) official website P856 (CC0); resolves 2026-11-29"
cnt={}; used=set()
def tryp(p):
    k,a,b,kind=p
    return p,okurl(a),okurl(b)
res=pmap(tryp,cand_pairs[:420])
for p,ua,ub in res:
    k,a,b,kind=p; sfx=a.split(".",1)[1]
    if not ua or not ub or cnt.get(sfx,0)>=quota.get(sfx,4): continue
    if a in used and b in used: continue
    ia,ib=info.get(a,("?",""))[0],info.get(b,("?",""))[0]
    if ia==ib and ia!="?": continue
    cnt[sfx]=cnt.get(sfx,0)+1
    for x,y,u in ((a,b,ua),(b,a,ub)):
        if x in used: continue
        used.add(x)
        if kind=="edit": why=f"{k} edit(s) from {y} (labels {x.split('.')[0]} vs {y.split('.')[0]}); both are different real organisations"
        else: why=f"shares the word '{kind[6:]}' with {y}; both are different real organisations"
        row("near_neighbours",u,why,srcof(x))
# --- token inside word
tsel=json.load(open(B+"tok_raw.json"))["tsel"]
def tp(x):
    t,rk,d=x; return x,okurl(d)
tc={}
for (t,rk,d),u in pmap(tp,tsel):
    if not u or tc.get(t,0)>=3: continue
    l=d.split(".")[0]
    tc[t]=tc.get(t,0)+1
    row("token_inside_word",u,f"contains brand token '{t}' inside the longer word '{l}'; not a whole token, so the brand-plus-word rule must not fire",MAJ+str(rk))
# --- id_popular
idm=json.load(open(B+"idm_raw.json"))["idm"]
def ip(x):
    rk,d,t=x; return x,okurl(d)
n=0
for (rk,d,t),u in pmap(ip,idm):
    if not u or d in seed_dom or n>=75: continue
    n+=1
    row("id_popular",u,f"popular Indonesian site ({t} ending); an unknown-to-the-filter or abuse-heavy ending must not alone make it unsafe",MAJ+str(rk)+" (TLD "+t+")")
wsel=json.load(open(B+"wdsel_raw.json"))
wq={"go.id":18,"ac.id":18,"sch.id":10,"or.id":4,"co.id":10}
for sfx,q in wq.items():
    l=sorted(wsel.get(sfx,[]),key=lambda x:int(x[0][1:]))[:q*5]
    def wp(x):
        h=host_of(x[2]); return x,(("https://"+h+"/") if P("https://"+h+"/")[0]>0 else None)
    k=0
    for (item,label,site),u in pmap(wp,l):
        if not u or k>=q or reg(host_of(u)) in seed_dom: continue
        k+=1
        row("id_popular",u,f"Indonesian {sfx} site from an official directory-style source; sector ending {sfx}",f"Wikidata {item} ({label}) official website P856 (CC0); resolves 2026-11-29")
# --- global popular
glob=[(rk,d) for rk,d,t in maj[:700] if not t=="id" and not BAD.search(d)]
def gp(x):
    rk,d=x; return x,okurl(d)
g=0; gg={}
for (rk,d),u in pmap(gp,glob):
    if not u or g>=75 or (re.search(r"\d",d.split(".")[0]) and len(d.split(".")[0])>10): continue
    pre=d.split(".")[0]
    if gg.get(pre,0)>=1: continue
    gg[pre]=1; g+=1
    row("global_popular",u,"globally popular site; popular domains must stay safe despite being absent from any Indonesian list",MAJ+str(rk))
LG=["google.com","microsoft.com","apple.com","facebook.com","amazon.com","paypal.com","github.com","linkedin.com","dropbox.com","netflix.com","adobe.com","zoom.us","slack.com","atlassian.com","salesforce.com","shopify.com","ebay.com","cloudflare.com","wordpress.com","spotify.com","yahoo.com","instagram.com","reddit.com","stripe.com","x.com","openai.com","notion.so","office.com","live.com","mozilla.org","twitter.com","whatsapp.com","telegram.org","gitlab.com","bitbucket.org","stackoverflow.com"]
LG=[d for d in LG if d in majrank and majrank[d]<=3000]
LL={"login","accounts","account","signin","auth","id","sso","secure","myaccount","passport","identity","signup","sign-in"}
def fetch(d):
    fn=B+"downloads/globalpages/"+d+".html"
    subprocess.run(["curl","-sL","-m","20","--max-filesize","3000000","-A",UA,"-o",fn,"https://"+d+"/"])
    return d
pmap(fetch,LG,12)
loginhosts={}
pat=re.compile(r"https?:(?:\\?/){2}([a-z0-9-]+(?:\.[a-z0-9-]+)+)",re.I)
for d in LG:
    try: t=open(B+"downloads/globalpages/"+d+".html",errors="ignore").read()
    except Exception: continue
    for h in set(m.lower() for m in pat.findall(t)):
        if reg(h)==reg(d) and h.split(".")[0] in LL and h!=reg(d):
            loginhosts.setdefault(h,d)
def lp(h): return h,P("https://"+h+"/")[0]
for h,c in pmap(lp,sorted(loginhosts)):
    if c<=0: continue
    d=loginhosts[h]
    grp="scam_word_legit" if re.search(r"login|signin|sign-in|secure",h) else "global_popular"
    why=f"login or account host '{h}' of a large real service"+("; contains the scam word login or secure" if grp=="scam_word_legit" else "; account hosts must stay safe")
    row(grp,"https://"+h+"/",why,f"host linked from https://{d}/ fetched 2026-11-29; {d} {MAJ}{majrank[d]}")
# --- idn
def uni(h):
    try: return h.encode("ascii").decode("idna")
    except Exception: return None
def okidn(u):
    if any(c in u for c in "ßς‌‍"): return False
    for lab in u.split("."):
        sc=set()
        for ch in lab:
            if ch.isalpha(): sc.add(unicodedata.name(ch,"?").split()[0])
        if "LATIN" in sc and (sc&{"CYRILLIC","GREEK"}): return False
        if len(sc)>1 and "LATIN" not in sc: return False
    return not BAD.search(u)
def scr(u):
    s=set()
    for ch in u:
        if ch.isalpha():
            nm=unicodedata.name(ch,"?").split()[0]
            if nm=="LATIN" and ord(ch)<128: continue
            s.add(nm)
    return sorted(s)[0] if s else None
idncand=[]
for item,label,site in wd(B+"downloads/wd_idn/idn.tsv"):
    h=host_of(site)
    if not h: continue
    if h.isascii(): ph=h
    else:
        try: ph=h.encode("idna").decode()
        except Exception: continue
    u=uni(ph)
    if u and not u.isascii() and okidn(u): idncand.append((u,ph,f"Wikidata {item} ({label}) official website P856 (CC0); resolves 2026-11-29"))
seen=set(); ic=[]
for u,ph,s in idncand:
    if u in seen: continue
    seen.add(u); ic.append((u,ph,s))
random.shuffle(ic); ic=ic[:400]
def idp(x):
    u,ph,s=x; return x,P("https://"+ph+"/")[0]
bys={}
for (u,ph,s),c in pmap(idp,ic):
    if c<=0: continue
    sc=scr(u) or "LATIN-ACCENTED"
    bys.setdefault(sc,[]).append((u,ph,s))
order=[]
while any(bys.values()) and len(order)<60:
    for k in list(bys):
        if bys[k]: order.append((k,)+bys[k].pop(0))
for sc,u,ph,s in order[:60]:
    row("idn_legit","https://"+u+"/",f"internationalised domain ({sc.lower()} script or accents), punycode {ph}; non-Latin or accented letters alone must not flag it",s)
# --- free hosting
SUF=["github.io","web.app","blogspot.com","vercel.app","pages.dev","sites.google.com"]
fr={}
for item,label,site in wd(B+"downloads/wd_free/free.tsv"):
    h=host_of(site)
    s=next((x for x in SUF if h==x or h.endswith("."+x)),None)
    if not s: continue
    low=site.lower()
    if BAD.search(low): continue
    if any((re.search(r"(?<![a-z])"+re.escape(t)+r"(?![a-z])",low) if len(t)<=4 else t in low) for t in tokens): continue
    if re.search(r"login|promo|hadiah|undian|klaim|verifikasi|bonus|gratis",low): continue
    fr.setdefault(s,[]).append((site.replace("http://","https://",1),item,label))
def fp(x):
    return x,P(x[0])[0]
fsel=[]
for s,l in fr.items():
    random.shuffle(l); fsel+=l[:40]
fcnt={}
for (u,item,label),c in pmap(fp,fsel):
    h=host_of(u); s=next(x for x in SUF if h==x or h.endswith("."+x))
    if c!=200 or fcnt.get(s,0)>=9: continue
    fcnt[s]=fcnt.get(s,0)+1
    row("free_hosting_legit",u,f"real page on user-content host {s}; no brand token in host or path, so only the hosting suffix is unusual",f"Wikidata {item} ({label}) official website P856 (CC0); HTTP 200 2026-11-29")
# --- scam words (hand-picked from Majestic candidates that are recognisable real services)
CUR={"login":["login.vk.ru","b2clogin.com","onelogin.com","login.gov","simplelogin.io","multilogin.com","loginradius.com","gologin.com"],
"gratis":["gratisography.com","recetasgratis.net"],"giveaway":["giveawayoftheday.com"],
"claim":["reclaim.ai","reclaimthenet.org","claimsjournal.com","youracclaim.com","unclaimed.org","claimajob.com","unclaimedbaggage.com","exclaimer.com"],
"verify":["e-verify.gov","doubleverify.com","scanverify.com","iverify.com","verifythis.com"],
"promo":["promosimple.com","promodj.com","easypromosapp.com","promo.com","uppromote.com","firstpromoter.com","promobil.de"],
"bonus":["bonusly.com","bonus.ly"]}
for w,ds in CUR.items():
    for d in ds:
        assert d in majrank,d
        u=okurl(d)
        if u: row("scam_word_legit",u,f"legitimate service whose domain contains the scam word '{w}' used innocently",MAJ+str(majrank[d]))
# --- plain http and ports
pw=[]
for item,label,site in wd(B+"downloads/wd_port/port.tsv"):
    h=host_of(site)
    if not h or re.fullmatch(r"[\d.]+",h) or BAD.search(h): continue
    pm=re.match(r"^(https?)://[^/:]+:(\d+)",site)
    if not pm: continue
    sch,port=pm.group(1),pm.group(2)
    if (sch,port) in (("http","80"),("https","443")): continue
    if sch=="http": continue
    u=re.match(r"^(https?://[^/]+/)",site+"/").group(1)
    pw.append((u,item,label,port))
random.shuffle(pw)
def pp(x): return x,P(x[0])[0]
k=0
for (u,item,label,port),c in pmap(pp,pw[:160]):
    if c<=0 or k>=30: continue
    k+=1
    row("plain_http_and_ports",u,f"legitimate site on unusual port {port}",f"Wikidata {item} ({label}) official website P856 (CC0); answers 2026-11-29")
def hp(x):
    rk,d,t=x
    for h in (d,"www."+d):
        c,fu=P("https://"+h+"/")
        if c>0: return x,None
    for h in (d,"www."+d):
        c,fu=P("http://"+h+"/")
        if c>0 and fu.startswith("http://"): return x,"http://"+h+"/"
    return x,None
k=0
for (rk,d,t),u in pmap(hp,[x for x in idm if x[2] in ('ac.id','go.id','sch.id','or.id','mil.id','desa.id')][:500]):
    if not u or k>=30 or d in seed_dom or t not in ("ac.id","go.id","sch.id","or.id","mil.id","desa.id"): continue
    k+=1
    row("plain_http_and_ports",u,"answers only over plain http (https request fails, no redirect to https); one weak signal alone must not warn",MAJ+str(rk)+"; https failed and http answered 2026-11-29")
json.dump(rows,open(B+"rows_all.json","w"))
print(collections.Counter(r["group"] for r in rows))
