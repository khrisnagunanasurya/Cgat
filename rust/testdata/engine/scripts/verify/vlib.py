"""Shared helpers for the verifier. Run with python3 -I. Self-check: python3 -I vlib.py"""
import re, sys
S = __import__("os").environ.get("CORPUS_WORK","work")+'/'
D = S + 'downloads/'
OUT = __import__("os").environ.get("CORPUS_OUT",".")+'/'

def read_tsv(name):
    """returns (comment_lines, header_list, rows as list of lists). Raises on bad UTF-8."""
    raw = open(OUT + name, 'rb').read().decode('utf-8')  # strict
    lines = raw.split('\n')
    if lines and lines[-1] == '': lines.pop()
    comments = []; header = None; rows = []
    for l in lines:
        if l.startswith('#'): comments.append(l)
        elif header is None: header = l.split('\t')
        else: rows.append(l.split('\t'))
    return comments, header, rows

def write_tsv(name, comments, header, rows):
    with open(OUT + name, 'w', encoding='utf-8', newline='') as f:
        for c in comments: f.write(c + '\n')
        f.write('\t'.join(header) + '\n')
        for r in rows: f.write('\t'.join(r) + '\n')

# Public Suffix List, ICANN + private, own implementation of the published algorithm
_rules = set(); _exc = set(); _wild = set()
def _load_psl():
    """loaded on first use, so check1_format.py runs from a plain checkout with no downloads"""
    if _rules: return
    for _l in open(D + 'psl/public_suffix_list.dat', encoding='utf-8'):
        _l = _l.strip().split(' ')[0]
        if not _l or _l.startswith('//'): continue
        if _l[0] == '!': _exc.add(_l[1:])
        elif _l.startswith('*.'): _wild.add(_l[2:])
        else: _rules.add(_l)

def public_suffix(host):
    _load_psl()
    labels = host.lower().strip('.').split('.')
    best = 1  # default rule "*"
    for i in range(len(labels)):
        cand = '.'.join(labels[i:])
        if cand in _exc: return '.'.join(labels[i + 1:])
        n = len(labels) - i
        if cand in _rules: best = max(best, n)
        if i + 1 < len(labels) and '.'.join(labels[i + 1:]) in _wild: best = max(best, n)
    return '.'.join(labels[-best:])

def reg(host):
    """registrable domain, or '' when host is itself a public suffix or an IP"""
    host = host.lower().strip('.')
    if re.fullmatch(r'[\d.]+', host) or ':' in host: return ''
    ps = public_suffix(host)
    if host == ps: return ''
    rest = host[:-len(ps) - 1]
    return rest.split('.')[-1] + '.' + ps

def idna(host):
    try: return host.encode('idna').decode('ascii')
    except Exception: return host

if __name__ == '__main__':
    assert reg('www.bca.co.id') == 'bca.co.id'
    assert reg('bca.co.id.verifikasi-akun.xyz') == 'verifikasi-akun.xyz'
    assert reg('klikbca-login.web.app') == 'klikbca-login.web.app'
    assert reg('a.b.github.io') == 'b.github.io'
    assert reg('www.ck') == 'www.ck' and reg('a.b.ck') == 'a.b.ck'  # !www.ck exception, *.ck wildcard
    assert reg('co.id') == '' and reg('192.168.1.1') == ''
    print('vlib ok')
