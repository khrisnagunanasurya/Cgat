import sys,json,re
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+'/scripts')
import build as b
from collections import Counter
indo,gen,stat,n=b.run()
H='''# real-scams.tsv: real scam and phishing hosts/URLs taken from a public threat feed, to test how many brand-new scams the engine's scored signals catch with no blocklist entry.
# Built 2026-11-29 (feed files fetched 2026-11-29 about 19:47 UTC; see real-scams-sources.md). Every row is traceable to the raw feed file kept in the scratch folder. No URL here was opened, resolved or probed.
# Source (only one committed): Phishing.Database by Mitchell Krog and contributors, lists phishing-links-ACTIVE.txt and phishing-domains-ACTIVE.txt, https://github.com/mitchellkrogza/Phishing.Database , licence MIT (copyright notice must be kept: Copyright (c) 2018-2025 Mitchell Krog, Nissar Chababy, Phishing.Database Contributors).
# Other feeds were fetched and counted but NOT copied because their terms do not clearly allow redistribution or they need a key: see real-scams-sources.md.
# Columns (tab-separated, one case per line):
#   id               stable id, scam-0001 upward. Indonesia-relevant rows first (matched is a token), then the general sample (matched is "sample").
#   input            the URL (feed link list) or bare host (feed domain list) exactly as the feed gave it. Not normalised.
#   host             lower-cased host taken from input, port and trailing dot removed. Rows are de-duplicated on this column. Rows with userinfo (user@host) were skipped.
#   registrable_hint registrable domain by the Public Suffix List (ICANN and private sections, fetched 2026-11-29). May be empty when the host has no registrable part.
#   feed             feed list the row came from.
#   feed_date        date the feed gave for the row. These lists carry no per-row date, so it is empty.
#   matched          the whole token that made the row Indonesia-relevant, or "sample" for the general sample. For typo_or_homoglyph rows it is the brand the label is close to.
#   category         one of brand_plus_word, brand_in_subdomain, brand_in_path, typo_or_homoglyph, free_hosting, tunnel, apk_download, short_link, ip_host, punycode, gambling, other. First matching rule wins, in this order: ip_host, punycode, apk_download (path ends .apk), short_link (host on a short-link list), tunnel (ngrok, trycloudflare, loca.lt ...), gambling (matched is a gambling word), free_hosting (host under a free-hosting or user-content suffix), then by where the matched token sits: path only = brand_in_path; in a label left of the registrable domain = brand_in_subdomain; otherwise brand_plus_word. Typo rows: registrable label 1 or 2 edits from a protected brand, no hyphen. General rows with no structural category: brand_plus_word if a global brand token (paypal, microsoft ...) is in the host or path, else other. The category is a label from simple rules, not a verdict.
#   expect           always "recall": tracked, not gated. The target is "at least suspicious".
# Indonesia-relevant rule (scripts/build.py match()): lower-case host and path, split on every run of non-letters (dots, hyphens, digits, slashes, underscores ...), and keep the row if a whole token equals one of the brand or scam-word tokens below. "bri" never matches "bridge" and "bca" never matches "abcam". "pos"+"indonesia" also counts as posindonesia.
#   Brand tokens: bca klikbca mybca bri brimo bni mandiri livin btn bsi cimb permata danamon jago seabank dana ovo gopay gojek grab shopee shopeepay tokopedia lazada bukalapak blibli tiktok linkaja jenius akulaku kredivo jne jnt sicepat anteraja posindonesia pos telkomsel indosat xl axis tri smartfren pln bpjs pajak coretax djp kemenkeu bansos kemensos prakerja pertamina kai traveloka tiket
#   Scam words: verifikasi undian hadiah klaim bansos pinjol pinjaman undangan kurir resi paket tarif saldo kuota gratis login promo. Added as Indonesian gambling spam: slot gacor togel judi maxwin.
#   Host labels that are pure hex hashes or UUIDs (12+ characters of 0-9a-f and hyphens) are ignored, so a hash that happens to contain bca is not a match. Only the token with the best rank is recorded: brand before word, host before path. The very common token "login" is capped at 150 random rows. At most 3 rows per registrable domain, so one campaign cannot dominate.
# Rows whose only match is in the path and whose path looks like a compromised CMS (wp-content, wp-admin, cgi-bin ...) were dropped as likely hacked legitimate sites. Rows of the general sample with such paths were dropped too. Because of this rule no row here is marked as a hacked legitimate host.
# General sample: seeded random draw (seed 20261129) from hosts with no Indonesian token, in strata: ip_host, punycode, tunnel, free_hosting, odd TLD (.xyz .top .icu .cfd .sbs ...), global brand token, plain other, then topped up to 330.
# Caveats: the feed is a phishing list, and a few rows may be dead or hacked legitimate sites; ambiguous tokens (dana, xl, tri, kai, axis, grab, pos, tiket, login) can match non-Indonesian pages. Treat matched as how the row was picked, not as proof of who is impersonated.
'''
cols='id\tinput\thost\tregistrable_hint\tfeed\tfeed_date\tmatched\tcategory\texpect\n'
def cl(x): return re.sub(r'[\t\r\n]','%09',x)
out=H+cols;i=0
for r in indo+gen:
    i+=1
    u,h,rg,f,fd,m,c=r
    out+='\t'.join([f'scam-{i:04d}',cl(u),h,rg,f,fd,m,c,'recall'])+'\n'
open(b.OUT,'w',encoding='utf8').write(out)
print(len(indo),len(gen),i)
print(Counter(r[5] for r in indo).most_common(15))
# other feeds stats
B=b.B
def stats(path,kind):
    tot=ind=0;hosts=set()
    for l in open(path,encoding='utf8',errors='replace'):
        l=l.strip()
        if not l or l.startswith('#'):continue
        tot+=1
        if kind=='url': s=b.split_url(l); h,p=s if s else (l.split('/')[0].lower(),'')
        else: h,p=l.lower(),''
        if b.match(h,p): ind+=1
    return tot,ind
for n_,pth,k in [('openphish','openphish/feed.txt','url'),('phishingarmy','phishingarmy/phishing_army_blocklist.txt','host'),('certpl','certpl/domains.txt','host'),('phishunt','phishunt/phishunt.txt','url')]:
    print(n_,stats(B+pth,k))
