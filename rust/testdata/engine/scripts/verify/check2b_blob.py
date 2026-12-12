"""Check 2b: Indonesia-relevant rows whose token is only ever found inside a mixed letter+digit blob (hash, id), never as a clean token. python3 -I"""
import sys, re, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
def clean_hit(text, tok):
    """True if tok appears as a whole alphanumeric chunk, or a chunk that is tok with only digits before/after it"""
    for chunk in re.split(r'[^a-z0-9]+', text.lower()):
        if re.fullmatch(r'\d*' + tok + r'\d*', chunk): return True
    return False
def suspects():
    _, h, rows = read_tsv('real-scams.tsv')
    out = []
    for r in rows:
        rid, inp, host, rh, feed, _, matched, cat, exp = r
        if matched == 'sample' or cat == 'typo_or_homoglyph': continue
        text = inp
        toks = ['pos', 'indonesia'] if matched == 'posindonesia' else [matched]
        if not all(clean_hit(text, t) for t in toks): out.append(r)
    return out
if __name__ == '__main__':
    s = suspects()
    print(len(s), collections.Counter(r[6] for r in s).most_common())
    for r in s: print(r[0], r[6], r[7], r[1][:150])
