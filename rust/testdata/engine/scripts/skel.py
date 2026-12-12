import unicodedata, re, os
CONF=__import__("os").environ.get("CORPUS_WORK","work")+'/downloads/confusables/confusables.txt'
MAP={}
for line in open(CONF,encoding='utf-8-sig'):
    line=line.split('#')[0].strip()
    if not line: continue
    f=[x.strip() for x in line.split(';')]
    src=chr(int(f[0],16)); dst=''.join(chr(int(h,16)) for h in f[1].split())
    MAP[src]=dst
def skeleton(s):
    s=unicodedata.normalize('NFD',s)
    s=''.join(MAP.get(c,c) for c in s)
    return unicodedata.normalize('NFD',s)
def script(c):
    try: n=unicodedata.name(c)
    except ValueError: return '?'
    for k in ('LATIN','CYRILLIC','GREEK','ARMENIAN','CHEROKEE','HEBREW','ARABIC','FULLWIDTH','COPTIC','GEORGIAN'):
        if n.startswith(k): return k
    return n.split()[0]
