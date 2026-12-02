"""Descarrega o catálogo da PadelPROShop e grava os ficheiros de dados usados pelo build.

Saídas:
  dados/raquetes_raw.json  raquetes individuais (formato usado por normalizar.py)
  dados/outros_raw.json    sapatilhas e sacos (formato usado por outros.py)
  dados/cache_en.json      título, endereço e tabela em inglês de cada produto (só se pedem uma vez)
  dados/promocao.json      atualiza a lista de produtos da promoção ativa, se houver

Uso: python scripts/fetch.py
"""
import json, os, re, sys, time, html, datetime
from concurrent.futures import ThreadPoolExecutor
import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
SHOP = 'https://padelproshop.com'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; padelcoupon-catalog/1.0; +https://padelcoupon.com)'}
RACKET_TYPES = {'Palas'}
OTHER_TYPES = {'Zapatillas', 'Paletero', 'Mochila', 'Bolsas'}
S = requests.Session(); S.headers.update(UA)


def get(url, **kw):
    for i in range(5):
        try:
            r = S.get(url, timeout=30, **kw)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3 * (i + 1)); continue
            return r
        except requests.RequestException:
            time.sleep(3 * (i + 1))
    raise RuntimeError('falhou: ' + url)


def all_products(path='/products.json'):
    out, page = [], 1
    while True:
        j = get(f'{SHOP}{path}?limit=250&page={page}').json()
        if not j.get('products'): break
        out += j['products']; page += 1
    return out


ROW = re.compile(r'product-details-table__label">\s*(.*?)\s*</td>\s*<td class="product-details-table__value">\s*(.*?)\s*</td>', re.S)


def english(p, with_table):
    """Endereço, título e descrição em inglês (+ tabela de detalhes, se pedida)."""
    url = f"{SHOP}/en/products/{p['handle']}"
    if with_table:
        r = get(url)
    else:  # só precisamos do endereço final (a página tem ~2 MB)
        r = S.head(url, allow_redirects=True, timeout=30)
    if r.status_code != 200: return None
    handle = r.url.split('/products/')[1].split('?')[0]
    table = [[html.unescape(re.sub('<[^>]+>', '', a)).strip(), html.unescape(re.sub('<[^>]+>', '', b)).strip()]
             for a, b in ROW.findall(r.text)] if with_table else None
    j = get(f'{SHOP}/en/products/{handle}.js').json()
    return {'handle': handle, 'title': j['title'], 'description': j.get('description', ''), 'table': table}


def main():
    t0 = time.time()
    prods = all_products()
    print('produtos na loja', len(prods))
    rackets = [p for p in prods if p['product_type'] in RACKET_TYPES and not p['title'].lower().startswith('pack')]
    others = [p for p in prods if p['product_type'] in OTHER_TYPES]
    cache = json.load(open(P('dados', 'cache_en.json'), encoding='utf-8')) if os.path.exists(P('dados', 'cache_en.json')) else {}
    todo = [p for p in rackets + others if str(p['id']) not in cache]
    print('a pedir em inglês', len(todo))

    def job(p):
        try:
            e = english(p, p['product_type'] in ('Palas', 'Zapatillas'))
            time.sleep(0.2)
            return str(p['id']), e
        except Exception as ex:
            print('erro', p['handle'], ex, file=sys.stderr); return str(p['id']), None
    with ThreadPoolExecutor(4) as ex:
        for pid, e in ex.map(job, todo):
            if e: cache[pid] = e
    live = {str(p['id']) for p in rackets + others}
    cache = {k: v for k, v in cache.items() if k in live}
    json.dump(cache, open(P('dados', 'cache_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    R = []
    for p in rackets:
        e = cache.get(str(p['id']))
        if not e: continue
        R.append({'id': p['id'], 'product_type': p['product_type'], 'vendor': p['vendor'], 'tags': p['tags'],
                  'title_es': p['title'], 'handle_es': p['handle'],
                  'variants': [{'id': v['id'], 'title': v['title'], 'sku': v.get('sku'), 'price': v['price'],
                                'compare_at_price': v.get('compare_at_price'), 'available': v['available']} for v in p['variants']],
                  'images': [i['src'] for i in p['images']], 'body_es': p['body_html'],
                  'title_en': e['title'], 'handle_en': e['handle'], 'body_en': e['description'], 'detalhes_en': e['table'] or []})
    O = []
    for p in others:
        e = cache.get(str(p['id']))
        if not e: continue
        v0 = p['variants'][0]
        price = min(float(v['price']) for v in p['variants'])
        rrp = max([float(v.get('compare_at_price') or 0) for v in p['variants']] + [price])
        O.append({'id': p['id'], 'type': p['product_type'], 'brand': p['vendor'], 'title_es': p['title'], 'title': e['title'],
                  'handle': e['handle'], 'price': price, 'rrp': rrp, 'available': any(v['available'] for v in p['variants']),
                  'sizes': [v['title'] for v in p['variants'] if v['available']], 'allSizes': [v['title'] for v in p['variants']],
                  'img': p['images'][0]['src'] if p['images'] else None, 'table': e['table'], 'tags': p['tags']})
    json.dump(R, open(P('dados', 'raquetes_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(O, open(P('dados', 'outros_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # promoção ativa: refresca as listas a partir das coleções da loja
    pp = P('dados', 'promocao.json')
    if os.path.exists(pp):
        pr = json.load(open(pp, encoding='utf-8'))
        today = datetime.date.today().isoformat()
        if pr['start'] <= today <= pr['end']:
            try:
                pr['rackets_ids'] = [x['id'] for x in all_products(f"/collections/{pr['rackets_collection']}/products.json")]
                pr['top_ids'] = [x['id'] for x in all_products(f"/collections/{pr['top_collection']}/products.json")]
                ids = []
                for c in pr.get('products_collections', []):
                    ids += [x['id'] for x in all_products(f'/collections/{c}/products.json')]
                if ids: pr['products_ids'] = ids
                json.dump(pr, open(pp, 'w', encoding='utf-8'), indent=1)
            except Exception as ex:
                print('promoção: não atualizada', ex, file=sys.stderr)
    print(f'raquetes {len(R)}  outros {len(O)}  em {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
