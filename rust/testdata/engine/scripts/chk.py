import sys,re
sys.path.insert(0,__import__("os").environ.get("CORPUS_WORK","work")+"/scripts")
from cands import rows
D=__import__("os").environ.get("CORPUS_WORK","work")+"/downloads/brandpages/"
fetch={}
for l in open(__import__("os").environ.get("CORPUS_WORK","work")+"/brandfetch.tsv"):
    a=l.rstrip("\n").split("\t"); fetch[a[1]]=a
for b,s,d,t in rows:
    a=fetch[d]; code=a[2].split()[0]
    try: h=open(D+d+".html",errors="ignore").read().lower()
    except: h=""
    toks=[x for x in t.split(",")]
    hit=[x for x in toks if len(x)>2 and x in h]
    print(b,d,code,len(h),",".join(hit) or "-",sep="\t")
