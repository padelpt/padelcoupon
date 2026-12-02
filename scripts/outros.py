"""Sapatilhas e sacos: ficha simples, juntada ao catálogo do site.

Entrada:  dados/outros_raw.json, dados/promocao.json
Saída:    acrescenta 'products' a site/catalog.json e site/catalog.js
Uso:      python scripts/outros.py   (depois de normalizar.py)
"""
import json, os, re, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
CODE, DISC = 'PADELPT', 0.10
SUB = {'Paletero': 'Racket bag', 'Mochila': 'Backpack', 'Bolsas': 'Bag'}

def gender(r):
    g = dict(r.get('table') or []).get('Gender', '')
    t = r['title_es'].lower()
    if 'junior' in g.lower() or re.search(r'junior|niñ', t): return 'Junior'
    w = 'women' in g.lower() or 'mujer' in t
    m = bool(re.search(r'\bmen\b|\bman\b', g.lower())) or 'hombre' in t
    if w and m: return 'Unisex'
    if w: return 'Women'
    return 'Men'

def size_key(s):
    m = re.match(r'[\d.]+', s.replace(',', '.'))
    return float(m.group()) if m else 999

def main():
    raw = json.load(open(P('dados', 'outros_raw.json'), encoding='utf-8'))
    pr = json.load(open(P('dados', 'promocao.json'), encoding='utf-8'))
    on = pr['start'] <= datetime.date.today().isoformat() <= pr['end']
    pids = set(pr.get('products_ids', [])) if on else set()
    rank = json.load(open(P('dados', 'mais_vendidos.json'), encoding='utf-8')) if os.path.exists(P('dados', 'mais_vendidos.json')) else {}
    out = []
    for r in raw:
        shoe = r['type'] == 'Zapatillas'
        name = re.sub(r'\s+Padel (Shoes|Trainers|Sneakers)\b', '', r['title']).strip()
        year = re.search(r'(20\d\d)', r['title_es'])
        sizes = sorted(set(r['sizes']), key=size_key) if shoe else []
        out.append({
            'id': r['id'], 'rank': rank.get(r['handle']), 'cat': 'shoes' if shoe else 'bags', 'sub': gender(r) if shoe else SUB.get(r['type'], 'Bag'),
            'brand': r['brand'], 'name': name, 'year': year.group(1) if year else None,
            'url': 'https://padelproshop.com/en/products/' + r['handle'],
            'buy': f'https://padelproshop.com/discount/{CODE}?redirect=/en/products/' + r['handle'],
            'img': r['img'], 'available': r['available'], 'price': r['price'], 'rrp': max(r['price'], r['rrp']),
            'priceCode': round(r['price'] * (1 - DISC), 2), 'sizes': [s for s in sizes if s != 'Default Title'],
            'promo': r['id'] in pids,
        })
    out.sort(key=lambda x: (not x['available'], -x['price']))
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    cat['products'] = out
    payload = json.dumps(cat, ensure_ascii=False, separators=(',', ':'))
    open(P('site', 'catalog.json'), 'w', encoding='utf-8').write(payload)
    open(P('site', 'catalog.js'), 'w', encoding='utf-8').write('window.CATALOG=' + payload + ';')
    import collections
    print('produtos', len(out), dict(collections.Counter((x['cat'], x['sub']) for x in out)), 'em stock', sum(x['available'] for x in out), 'promo', sum(x['promo'] for x in out))

if __name__ == '__main__':
    main()
