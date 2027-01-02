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
SECTION = {'id': 'template--26596132454705__main'}   # secção da página de produto que tem a tabela de detalhes
BUDGET = int(os.environ.get('FETCH_BUDGET_MIN', '50')) * 60  # minutos máximos a pedir produtos novos por execução


class Blocked(Exception):
    pass


def get(url, **kw):
    """Pedido com novas tentativas. Se a loja limitar os pedidos (429/430 ou uma página em vez de JSON),
    espera cada vez mais (15 s, 30 s, 60 s, 90 s) antes de desistir."""
    want_json = '.json' in url.split('?')[0] or url.split('?')[0].endswith('.js')
    waits = [15, 30, 60, 90]
    last = ''
    for i in range(len(waits) + 1):
        try:
            r = S.get(url, timeout=30, **kw)
            bad = r.status_code in (429, 430) or r.status_code >= 500
            if want_json and r.status_code == 200 and 'json' not in (r.headers.get('content-type') or '') and 'javascript' not in (r.headers.get('content-type') or ''):
                bad = True
            if not bad:
                return r
            last = f'{r.status_code} {r.headers.get("content-type")}'
        except requests.RequestException as ex:
            last = str(ex)
        if i < len(waits):
            print(f'loja: resposta inesperada ({last}), nova tentativa em {waits[i]} s', flush=True)
            time.sleep(waits[i])
    raise Blocked(f'{url}: {last}')


def all_products(path='/products.json'):
    out, page = [], 1
    while True:
        r = get(f'{SHOP}{path}?limit=250&page={page}')
        print('DIAG', r.status_code, r.headers.get('content-type'), r.url, dict((k, v) for k, v in r.headers.items() if k.lower() in ('server', 'cf-ray', 'location', 'retry-after', 'x-shopify-stage', 'content-length')), repr(r.text[:400]), flush=True)
        j = r.json()
        if not j.get('products'): break
        out += j['products']; page += 1
    return out


def en_handles_from_sitemap():
    """Mapa foto -> endereço em inglês, a partir dos sitemaps /en/ da loja (poucos pedidos para todos os produtos)."""
    out = {}
    try:
        idx = get(f'{SHOP}/sitemap.xml').text
        for loc in re.findall(r'<loc>(https://[^<]+/en/sitemap_products_\d+\.xml[^<]*)</loc>', idx):
            xml = get(html.unescape(loc)).text
            for block in re.findall(r'<url>(.*?)</url>', xml, re.S):
                u = re.search(r'<loc>[^<]*/en/products/([^<?]+)</loc>', block)
                im = re.search(r'<image:loc>([^<?]+)', block)
                if u and im: out[im.group(1).split('/')[-1]] = u.group(1)
    except Exception as ex:
        print('sitemap: falhou', ex, file=sys.stderr, flush=True)
    return out


SITEMAP = {}

# coleções da loja usadas para a ordem de "mais vendidos" (handles em espanhol; a loja redireciona para o inglês)
BEST_COLLECTIONS = {'rackets': ['palas-padel'], 'shoes': ['zapatillas-padel'], 'bags': ['paleteros-padel', 'bolsas-padel']}
GRID_SECTION = 'template--26596133339441__main'   # secção da grelha de produtos na página de coleção


def bestsellers():
    """Posição de cada produto (endereço em inglês) na ordem 'best-selling' da loja. 0 = mais vendido."""
    rank = {}
    for cat, cols in BEST_COLLECTIONS.items():
        for col in cols:
            pos = 0
            for page in range(1, 80):
                try:
                    r = get(f'{SHOP}/en/collections/{col}?sort_by=best-selling&page={page}&section_id={GRID_SECTION}')
                except Exception as ex:
                    print('mais vendidos: falhou', col, page, ex, file=sys.stderr, flush=True); break
                if r.status_code != 200: break
                handles = list(dict.fromkeys(re.findall(r'href="/en/products/([^"?#]+)', r.text)))
                if not handles: break
                for h in handles:
                    if h not in rank or pos < rank[h]: rank[h] = pos
                    pos += 1
                time.sleep(0.3)
            print(f'  mais vendidos {col}: {pos}', flush=True)
    return rank



def clean(t):
    return html.unescape(re.sub('<[^>]+>', '', t)).strip()


ROW = re.compile(r'product-details-table__label">\s*(.*?)\s*</td>\s*<td class="product-details-table__value">\s*(.*?)\s*</td>', re.S)


def english(p, with_table):
    """Endereço, título e descrição em inglês (+ tabela de detalhes, se pedida)."""
    url = f"{SHOP}/en/products/{p['handle']}"
    table = None
    if not with_table:
        img = p['images'][0]['src'].split('?')[0].split('/')[-1] if p['images'] else None
        handle = SITEMAP.get(img)
        if not handle:
            r = S.head(url, allow_redirects=True, timeout=30)
            if r.status_code != 200: return None
            handle = r.url.split('/products/')[1].split('?')[0]
        j = get(f'{SHOP}/en/products/{handle}.js')
        if j.status_code != 200: return None
        return {'handle': handle, 'title': j.json()['title'], 'description': '', 'table': None}
    if with_table:
        # pede só a secção com a tabela (~170 KB em vez dos ~2 MB da página inteira)
        r = get(url + '?section_id=' + SECTION['id'])
        if r.status_code != 200 or 'product-details-table' not in r.text:
            r = get(url)  # o tema pode ter mudado: página inteira e volta a descobrir a secção
            m = re.search(r'id="shopify-section-(template--\d+__main)"', r.text)
            if m: SECTION['id'] = m.group(1)
        if r.status_code != 200: return None
        table = [[clean(a), clean(b)] for a, b in ROW.findall(r.text)]
    handle = r.url.split('/products/')[1].split('?')[0]
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', r.text, re.S)
    if h1 and clean(h1.group(1)):
        title = clean(h1.group(1))
    else:
        title = get(f'{SHOP}/en/products/{handle}.js').json()['title']
    return {'handle': handle, 'title': title, 'description': '', 'table': table}


STAMP = None


def main():
    t0 = time.time()
    stamp = P('dados', 'ultima_descarga.txt')
    min_h = float(os.environ.get('FETCH_MIN_HOURS', '0'))
    if min_h and os.path.exists(stamp):
        try:
            last = datetime.datetime.fromisoformat(open(stamp).read().strip())
            age = (datetime.datetime.utcnow() - last).total_seconds() / 3600
            if age < min_h:
                print(f'catálogo descarregado há {age:.1f} h: usa os dados que já temos (menos pedidos à loja)')
                return
        except ValueError:
            pass
    try:
        prods = all_products()
    except Blocked as ex:
        if os.path.exists(P('dados', 'raquetes_raw.json')):
            print(f'AVISO: a loja não respondeu ({ex}). O site é gerado com os dados da última descarga.', flush=True)
            return
        raise
    print('produtos na loja', len(prods))
    rackets = [p for p in prods if p['product_type'] in RACKET_TYPES and not p['title'].lower().startswith('pack')]
    others = [p for p in prods if p['product_type'] in OTHER_TYPES]
    cache = json.load(open(P('dados', 'cache_en.json'), encoding='utf-8')) if os.path.exists(P('dados', 'cache_en.json')) else {}
    todo = [p for p in rackets + others if str(p['id']) not in cache]
    print('a pedir em inglês', len(todo), flush=True)
    if any(p['product_type'] not in ('Palas', 'Zapatillas') for p in todo):
        SITEMAP.update(en_handles_from_sitemap()); print('sitemap', len(SITEMAP), flush=True)

    # raquetes primeiro (são o centro do site), depois sapatilhas e sacos
    todo.sort(key=lambda p: 0 if p['product_type'] == 'Palas' else 1)

    def job(p):
        if time.time() - t0 > BUDGET: return str(p['id']), None
        try:
            e = english(p, p['product_type'] in ('Palas', 'Zapatillas'))
            time.sleep(0.3)
            return str(p['id']), e
        except Exception as ex:
            print('erro', p['handle'], ex, file=sys.stderr, flush=True); return str(p['id']), None
    done = 0
    with ThreadPoolExecutor(2) as ex:
        for pid, e in ex.map(job, todo):
            done += 1
            if e: cache[pid] = e
            if done % 50 == 0:
                print(f'  {done}/{len(todo)} ({time.time() - t0:.0f}s)', flush=True)
                json.dump(cache, open(P('dados', 'cache_en.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    if time.time() - t0 > BUDGET:
        print('limite de tempo atingido: os restantes ficam para a próxima execução', flush=True)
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
    rank = bestsellers()
    if rank:
        json.dump(rank, open(P('dados', 'mais_vendidos.json'), 'w', encoding='utf-8'))
    open(stamp, 'w').write(datetime.datetime.utcnow().isoformat(timespec='minutes'))
    print(f'raquetes {len(R)}  outros {len(O)}  mais vendidos {len(rank)}  em {time.time() - t0:.0f}s')


if __name__ == '__main__':
    try:
        main()
    except Blocked as ex:
        if not os.path.exists(P('dados', 'raquetes_raw.json')):
            raise
        print(f'AVISO: a loja deixou de responder a meio ({ex}). O site é gerado com os dados da última descarga.', flush=True)
