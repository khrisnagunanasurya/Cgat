"""Check 4: App Store listing (seller name + seller URL) for brands whose domain has only a DV certificate and no Wikidata statement. python3 -I"""
import sys, json, urllib.request, urllib.parse, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from vlib import *
TERMS = ['SeaBank', 'Jenius', 'ShopeePay', 'LinkAja', 'Akulaku', 'Kredivo', 'Shopee', 'J&T Express', 'Ninja Xpress', 'AXISNET', 'PLN Mobile', 'MyPertamina', 'Tokopedia', 'DANA dompet digital', 'Bank Jago', 'OVO', 'GoPay', 'blu BCA Digital', 'Allo Bank', 'BRImo', 'BTN Mobile', 'KlikBCA', 'myBCA', 'HSBC Indonesia', 'Lazada', 'Telkomsel', 'myIM3', 'Kredivo']
for t in TERMS:
    fn = D + 'verify_appstore/' + ''.join(c if c.isalnum() else '_' for c in t) + '.json'
    try: raw = open(fn, 'rb').read()
    except FileNotFoundError:
        u = 'https://itunes.apple.com/search?' + urllib.parse.urlencode({'term': t, 'country': 'id', 'entity': 'software', 'limit': 5})
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'corpus-verifier/1.0'}), timeout=30).read()
        open(fn, 'wb').write(raw); time.sleep(3)
    for r in json.loads(raw).get('results', [])[:3]:
        print(t, '|', r.get('trackName', '')[:40], '|', r.get('sellerName', '')[:45], '|', r.get('sellerUrl', '-'), '|', r.get('bundleId'))
