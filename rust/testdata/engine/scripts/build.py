import re,random,sys,csv
from collections import Counter,defaultdict
B=__import__("os").environ.get("CORPUS_WORK","work")+'/downloads/'
OUT=__import__("os").environ.get("CORPUS_OUT",".")+'/real-scams.tsv'
# PSL (ICANN + private)
rules=set();exc=set()
for l in open(B+'psl/public_suffix_list.dat',encoding='utf8'):
    l=l.strip()
    if not l or l.startswith('//'):continue
    (exc if l[0]=='!' else rules).add(l.lstrip('!'))
def reg(host):
    lab=host.split('.')
    if len(lab)<2:return ''
    n=1
    for i in range(len(lab)):
        s='.'.join(lab[i:])
        if s in exc: n=len(lab)-i-1;break
        if s in rules: n=max(n,len(lab)-i);
        elif '.'.join(['*']+lab[i+1:]) in rules and len(lab)-i>=1: n=max(n,len(lab)-i)
    return '.'.join(lab[-(n+1):]) if len(lab)>n else ''
def suffix(host):
    r=reg(host);return r.split('.',1)[1] if r else ''
AMBIG={'tri','xl','kai','axis','grab','dana','jago','tiket','tarif','paket','login','promo','gratis','pos','bri','btn','tiktok'}  # tier B: generic-word collisions
BRAND_A='bri btn tiktok bca klikbca mybca brimo bni mandiri livin bsi cimb permata danamon seabank ovo gopay gojek shopee shopeepay tokopedia lazada bukalapak blibli linkaja jenius akulaku kredivo jne jnt sicepat anteraja posindonesia telkomsel indosat smartfren pln bpjs pajak coretax djp kemenkeu bansos kemensos prakerja pertamina traveloka'.split()
BRAND_B='dana jago grab xl axis tri kai tiket pos'.split()
WORD_A='verifikasi undian hadiah klaim pinjol pinjaman undangan kurir resi saldo kuota'.split()
WORD_B='tarif paket gratis login promo'.split()
GAMB='slot gacor togel judi maxwin'.split()
ALLTOK={t:'A' for t in BRAND_A+WORD_A+GAMB}; ALLTOK.update({t:'B' for t in BRAND_B+WORD_B})
GAMBS=set(GAMB)
WORDS=set(WORD_A+WORD_B)
def toks(s): return [t for t in re.split(r'[^a-z]+',s.lower()) if t]
def match(host,path):
    """whole-token match; tokens split on any non-letter (dots, hyphens, digits, slashes...). Also joins 'pos'+'indonesia'. Returns (token,tier,where)"""
    ht=toks('.'.join(l for l in host.split('.') if not re.fullmatch(r'[0-9a-f-]{12,}',l)));pt=toks(path)
    def fix(t):
        out=[]
        for i,x in enumerate(t):
            out.append(x)
            if x=='pos' and i+1<len(t) and t[i+1]=='indonesia': out.append('posindonesia')
        return out
    best=None
    for where,tl in (('host',fix(ht)),('path',fix(pt))):
        for t in tl:
            if t in ALLTOK:
                c=(0 if ALLTOK[t]=='A' else 1, 0 if t not in WORDS else 1, 0 if where=='host' else 1)
                if best is None or c<best[0]: best=(c,t,ALLTOK[t],where)
    return best and best[1:]
FREE='web.app firebaseapp.com vercel.app pages.dev github.io blogspot.com weebly.com wixsite.com netlify.app workers.dev herokuapp.com glitch.me 000webhostapp.com godaddysites.com sites.google.com forms.gle surge.sh onrender.com framer.app webflow.io carrd.co edgeone.dev r2.dev repl.co replit.app my.canva.site canva.site notion.site gitbook.io azurewebsites.net appspot.com cloudfront.net s3.amazonaws.com myshopify.com wordpress.com yolasite.com webcindario.com infinityfreeapp.com epizy.com rf.gd byethost.com ukit.me mystrikingly.com site123.me jimdofree.com bubbleapps.io typedream.app lovable.app bolt.host vercel.com ipfs.io weeblysite.com page.link linktr.ee beacons.ai'.split()
TUN='ngrok.io ngrok-free.app ngrok.app ngrok.dev trycloudflare.com loca.lt localtunnel.me serveo.net pagekite.me lhr.life localhost.run playit.gg tunnelmole.net ngrok.pro'.split()
SHORT='bit.ly s.id tinyurl.com cutt.ly rb.gy shorturl.at t.co is.gd v.gd ow.ly goo.gl tiny.cc t.ly lnkd.in buff.ly rebrand.ly bitly.com shorturl.asia s.shopee.co.id l.wl.co qr.ae cli.re urlz.fr 1url.cc kutt.it tr.ee clck.ru'.split()
GAMB_ALL=set(GAMB)|{'casino','bet','jackpot','toto','poker','sbobet','gates','olympus','zeus','pragmatic','scatter'}
OLDBRANDS=['klikbca','tokopedia','shopee','mandiri','telkomsel','traveloka','bukalapak','gopay','blibli','lazada','indosat','kredivo','akulaku','jenius','seabank','linkaja','coretax','prakerja','pertamina','shopeepay','sicepat','anteraja','danamon','permata','livin']
GLOBAL='paypal apple amazon microsoft netflix facebook instagram google binance metamask coinbase dhl fedex usps whatsapp telegram linkedin office365 outlook dropbox docusign adobe steam roblox walmart ebay chase wellsfargo citi hsbc santander allegro orange vodafone'.split()
def ed(a,b,mx=2):
    if abs(len(a)-len(b))>mx:return 9
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1): c.append(min(p[j]+1,c[-1]+1,p[j-1]+(x!=y)))
        p=c
    return p[-1]
IPV4=re.compile(r'^\d{1,3}(\.\d{1,3}){3}$')
def split_url(u):
    m=re.match(r'^(https?)://([^/?#]*)([^#]*)',u,re.I)
    if not m:return None
    a=m.group(2); path=m.group(3)
    if '@' in a: return None   # userinfo: skip, ambiguous host
    host=a.lower().rstrip('.')
    port=''
    if ':' in host: host,port=host.rsplit(':',1)
    return host,path
def hostonly(h): return h.lower().strip().rstrip('.')
def categorize(host,path,tok,where):
    r=reg(host); sfx=suffix(host)
    if IPV4.match(host): return 'ip_host'
    if any(l.startswith('xn--') for l in host.split('.')): return 'punycode'
    if re.search(r'\.apk($|[?#])',path,re.I): return 'apk_download'
    if r in SHORT or host in SHORT: return 'short_link'
    if any(host==t or host.endswith('.'+t) for t in TUN): return 'tunnel'
    if tok in GAMBS|GAMB_ALL: return 'gambling'
    if any(host==t or host.endswith('.'+t) for t in FREE) or sfx in FREE: return 'free_hosting'
    if tok:
        rl=r.split('.')[0] if r else ''
        if where=='path': return 'brand_in_path'
        sub=host[:-len(r)-1] if r and host.endswith(r) and host!=r else ''
        if tok in toks(sub) and tok not in toks(rl): return 'brand_in_subdomain'
        return 'brand_plus_word'
    return 'other'
def typo(host):
    r=reg(host)
    if not r:return None
    lab=r.split('.')[0]
    if lab in OLDBRANDS or '-' in lab: return None
    for b in OLDBRANDS:
        if len(lab)>=5 and 0<ed(lab,b,2 if len(b)>=8 else 1)<=(2 if len(b)>=8 else 1): return b
    return None
def load():
    rows={}  # host -> (input,host,feed)
    pa=B+'pdb/phishing-links-ACTIVE.txt'
    for l in open(pa,encoding='utf8',errors='replace'):
        u=l.strip()
        if not u or u.startswith('#'):continue
        s=split_url(u)
        if not s:continue
        h,p=s
        if not h or ' ' in u:continue
        rows.setdefault(h,(u,h,p,'Phishing.Database phishing-links-ACTIVE'))
    nl=len(rows)
    for l in open(B+'pdb/phishing-domains-ACTIVE.txt',encoding='utf8',errors='replace'):
        h=hostonly(l)
        if not h or h.startswith('#') or '/' in h or ' ' in h or ':' in h:continue
        if h not in rows: rows[h]=(h,h,'','Phishing.Database phishing-domains-ACTIVE')
    return rows,nl

HACKED=re.compile(r'/(wp-content|wp-includes|wp-admin|wp-json|cgi-bin|administrator|components|plugins|themes|sites/default)/|/\.well-known/',re.I)
TEST={'amiprotected.it','www.amiprotected.it'}
ODD={'xyz','top','icu','cfd','sbs','cyou','click','vip','shop','buzz','rest','lol','site','online','live','work','monster','today','cc','tk','ml','ga','cf','gq','su','ru','cn','bond','digital','info','store'}
def run():
    rnd=random.Random(20261129)
    rows,nl=load()
    indo=[];gen=[]
    logins=[]
    for h,(u,_,p,f) in sorted(rows.items()):
        if h in TEST:continue
        m=match(h,p)
        if m:
            tok,tier,where=m
            if where=='path' and HACKED.search(p): continue
            cat=categorize(h,p,tok,where)
            if tok in WORDS or tier=='B' and tok=='login':
                pass
            r=(u,h,reg(h),f,'',tok,cat)
            (logins if tok=='login' else indo).append(r)
        else:
            t=typo(h)
            if t and not HACKED.search(p):
                indo.append((u,h,reg(h),f,'',t,'typo_or_homoglyph'))
            else: gen.append((h,u,p,f))
    rnd.shuffle(logins); indo+=logins[:150]
    rnd.shuffle(indo); cnt=Counter(); keep=[]
    for r in indo:
        k=r[2] or r[1]
        if cnt[k]<3: cnt[k]+=1; keep.append(r)
    indo=sorted(keep,key=lambda r:r[1])
    indo_n=len(indo)
    # general sample strata
    buck={}
    for h,u,p,f in gen:
        if HACKED.search(p) and not IPV4.match(h): continue
        cat=categorize(h,p,None,'host')
        gl=[t for t in toks(h)+toks(p) if t in GLOBAL]
        sfx=suffix(h)
        if cat=='other':
            if gl: cat='brand_plus_word'; k='global'
            elif sfx in ODD: k='oddtld'
            else: k='plain'
        else: k=cat
        buck.setdefault(k,[]).append((u,h,reg(h),f,'','sample',cat))
    quota={'ip_host':40,'punycode':40,'tunnel':40,'free_hosting':50,'apk_download':40,'short_link':20,'oddtld':50,'global':60,'plain':40,'gambling':0}
    gsel=[];stat={}
    for k,q in quota.items():
        l=buck.get(k,[]);rnd.shuffle(l);gsel+=l[:q];stat[k]=(len(l),min(q,len(l)))
    # top up to 300 from plain/oddtld/free if short
    left=[x for k in ('oddtld','plain','free_hosting','global') for x in buck.get(k,[])[quota[k]:]]
    rnd.shuffle(left)
    while len(gsel)<330 and left: gsel.append(left.pop())
    return indo,gsel,stat,len(rows)
if __name__=='__main__':
    indo,gsel,stat,n=run()
    print(len(indo),len(gsel),stat)
    print(Counter(r[6] for r in indo));print(Counter(r[6] for r in gsel))
