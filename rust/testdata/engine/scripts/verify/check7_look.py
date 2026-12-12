"""Check 7: lookalikes.tsv against confusables.txt skeletons and the plan-rule oracle. python3 -I check7_look.py"""
import sys, re, json, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
import oracle
RANK = {'safe': 0, 'suspicious': 1, 'dangerous': 2}
def unesc(s): return re.sub(r'\\u\{([0-9A-Fa-f]+)\}', lambda m: chr(int(m.group(1), 16)), s)
def run(verbose=True):
    c, h, rows = read_tsv('lookalikes.tsv')
    raws = [unesc(r[1]) for r in rows]
    ps = oracle.parse_many(raws)
    # offline unwrap (one level) for the two wrapper forms the plan names: judge the destination
    import urllib.parse
    for i, p in enumerate(ps):
        if not p['ok']: continue
        q = urllib.parse.parse_qs(p['search'][1:])
        dest = q.get('q', [None])[0] if p['host'] in ('google.com', 'www.google.com') and p['path'] == '/url' else q.get('u', [None])[0] if p['host'] == 'l.facebook.com' and p['path'] == '/l.php' else None
        if dest and re.match(r'^https?://', dest) and not re.match(r'^https?://l\.facebook\.com/l\.php', dest): raws[i] = dest
    ps = oracle.parse_many(raws)
    findings = []
    for r, raw, p in zip(rows, raws, ps):
        rid, _, base, tech, rule, exp, emin, note = r
        hard, strong, weak = oracle.signals(raw, p)
        if RANK[emin] > RANK[exp]: findings.append((rid, 'expect_min above expect', tech, exp, emin, ''))
        if base != '-' and reg(base) not in oracle.BRAND_DOMAINS: findings.append((rid, 'base brand domain not in brands-seed', tech, exp, emin, base))
        # what the oracle says the plan decides
        if hard == 'unreadable': dec = 'suspicious'
        elif hard == 'refuse': dec = 'refused'
        elif hard == 'dangerous-skeleton': dec = 'dangerous'
        elif hard in ('home', 'brand'): dec = 'safe'
        elif hard == 'short': dec = 'suspicious'
        elif strong: dec = 'suspicious'
        elif len(weak) >= 2: dec = 'weak>=2'
        else: dec = 'safe'
        detail = f'hard={hard} strong={strong} weak={weak} host={p.get("host")}'
        if exp == 'dangerous':
            uni = p.get('uni') or ''
            urg = reg(uni) if p['ok'] else ''
            ok = p['ok'] and base != '-' and oracle.skeleton(urg) == oracle.skeleton(base) and urg != base
            if not ok: findings.append((rid, 'dangerous without identical skeleton', tech, exp, emin, f'skel({urg})={oracle.skeleton(urg)!r} vs skel({base})={oracle.skeleton(base)!r} ' + detail))
            if ok and emin == 'suspicious' and 'mixed-script' not in strong and not (hard == 'dangerous-skeleton'): pass
        elif exp == 'safe':
            if dec not in ('safe',): findings.append((rid, 'safe row trips ' + dec, tech, exp, emin, detail))
        elif exp == 'suspicious':
            if dec == 'dangerous': findings.append((rid, 'suspicious row has identical skeleton (plan says dangerous)', tech, exp, emin, detail))
            elif dec == 'safe' and emin != 'safe': findings.append((rid, 'suspicious asserted (expect_min suspicious) but oracle finds no deciding rule', tech, exp, emin, detail))
            elif dec == 'weak>=2' and emin != 'safe': findings.append((rid, 'suspicious asserted on weak signals only (threshold-dependent)', tech, exp, emin, detail))
            elif dec == 'suspicious' and emin == 'safe': findings.append((rid, 'INFO expect_min safe although oracle sees a deciding rule', tech, exp, emin, detail))
    if verbose:
        cnt = collections.Counter(f[1] for f in findings)
        for k, v in cnt.most_common(): print(v, k)
        for f in findings:
            if not f[1].startswith('INFO'): print(' | '.join(f)[:420])
    return rows, findings
if __name__ == '__main__':
    rows, f = run()
    print('rows', len(rows), 'dangerous rows', sum(1 for r in rows if r[5] == 'dangerous'))
    print('base domains:', sorted({r[2] for r in rows}))
    if '--info' in sys.argv:
        for x in f:
            if x[1].startswith('INFO'): print(' | '.join(x)[:330])
