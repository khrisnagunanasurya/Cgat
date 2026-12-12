import sys,json,collections
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from common import *
rows=json.load(open(B+"rows_all.json"))
order=["brand_real","near_neighbours","token_inside_word","id_popular","global_popular","idn_legit","free_hosting_legit","scam_word_legit","plain_http_and_ports"]
seen=set(); out=[]
for g in order:
    for r in rows:
        if r["group"]!=g: continue
        k=r["input"].lower()
        if k in seen: continue
        seen.add(k); out.append(r)
hdr="""# legit.tsv - legitimate sites that the link-checking engine must keep safe (false-positive corpus).
# Date: 2026-11-29
# Sources (details and licences in legit-sources.md):
#   brands-seed.tsv in this folder (domains verified from the brands' own pages and Google Play listings) and links found on those fetched pages.
#   Wikidata official-website statements (P856), https://www.wikidata.org, CC0 1.0, redistributable.
#   Majestic Million, https://majestic.com/reports/majestic-million, Creative Commons Attribution 3.0 Unported, redistributable with attribution (attribution is kept in the source column).
#   Public Suffix List, https://publicsuffix.org/list/, MPL-2.0, used only to compute registrable domains (no rows copied from it).
#   Phishing.Database (MIT), https://github.com/Phishing-Database/Phishing.Database, used only to drop any host or registrable domain it lists. No row comes from it.
#   Tranco was reviewed and not used: its terms do not clearly allow redistribution (see legit-sources.md).
# Liveness: for most rows the host answered an HTTPS (or stated http) request on 2026-11-29. Only legitimate sites were fetched; no threat-feed URL was ever opened.
# Columns (tab-separated):
#   id         stable id, legit-0001 upward
#   input      full URL to feed to the engine (https unless the group is plain_http_and_ports)
#   host       host part of input, as written in input (internationalised names are in Unicode form)
#   why_tricky what could make a naive checker flag it
#   group      brand_real, near_neighbours, token_inside_word, id_popular, global_popular, idn_legit, free_hosting_legit, scam_word_legit or plain_http_and_ports
#   expect     always safe
#   must_not   always dangerous (the hard gate is zero dangerous verdicts)
#   source     page or list the row came from
id\tinput\thost\twhy_tricky\tgroup\texpect\tmust_not\tsource
""".replace("\\t","\t")
with open(OUT+"legit.tsv","w",encoding="utf-8") as f:
    f.write(hdr)
    for i,r in enumerate(out,1):
        fld=[f"legit-{i:04d}",r["input"],r["host"],r["why"],r["group"],"safe","dangerous",r["source"]]
        assert all("\t" not in x and "\n" not in x for x in fld),fld
        f.write("\t".join(fld)+"\n")
print(len(out),collections.Counter(r["group"] for r in out))
