"""Gera as páginas do site a partir de templates/index.html.

  site/index.html                              raquetes (página principal)
  site/padel-shoes/index.html                  sapatilhas
  site/padel-bags/index.html                   sacos e paleteros
  site/padelproshop-discount-code/index.html   página do código de desconto
  site/sitemap.xml, site/robots.txt, site/CNAME

Uso: python scripts/paginas.py            (site final, domínio em DOMAIN)
     python scripts/paginas.py --preview  (uma só página, links por #, para pré-visualizar)
"""
import json, os, sys, datetime, html

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
DOMAIN = 'padelcoupon.com'
URL = f'https://{DOMAIN}'


def intro(h, text):
    return f'<div class="intro"><h2>{h}</h2><p>{text}</p></div>'


def pages(cat):
    n_r = sum(r['available'] for r in cat['rackets'])
    prods = cat.get('products', [])
    n_s = sum(p['available'] for p in prods if p['cat'] == 'shoes')
    n_b = sum(p['available'] for p in prods if p['cat'] == 'bags')
    return [
        dict(path='', cat='rackets',
             title='PadelPROShop Discount Code PADELPT – 10% Off | Compare Padel Rackets',
             desc=f'PadelPROShop discount code PADELPT: 10% off everything, sale items included. Compare {n_r} padel rackets in stock by price, level, shape and weight.',
             h1='Compare padel rackets, find the best price and save 10% more',
             lede='Rackets, padel shoes and bags from the top brands in one place: filter by budget, level and play style, compare rackets side by side and check out with our discount code.',
             intro=''),
        dict(path='padel-shoes/', cat='shoes',
             title='Padel Shoes Deals + 10% Discount Code PADELPT | padelcoupon',
             desc=f'Compare {n_s} padel shoes in stock from Asics, Bullpadel, Head, adidas and more. Filter by size and gender and save an extra 10% with code PADELPT.',
             h1='Padel shoes at the best price, plus 10% off with our code',
             lede='Find padel shoes in your size from the top brands, see which ones are on sale today and get an extra 10% off at checkout with code PADELPT.',
             intro=intro('Padel shoes', f'{n_s} pairs in stock. Choose your gender and EU size to see only the shoes you can actually order; prices already include the 10% PADELPT discount.')),
        dict(path='padel-bags/', cat='bags',
             title='Padel Racket Bags & Backpacks Deals + 10% Discount Code | padelcoupon',
             desc=f'Compare {n_b} padel racket bags, backpacks and bags in stock. See today\'s deals and save an extra 10% with discount code PADELPT.',
             h1='Padel racket bags and backpacks, with 10% off on top',
             lede='Racket bags, backpacks and sports bags from the best padel brands, with sale prices and an extra 10% off using code PADELPT.',
             intro=intro('Padel bags', f'{n_b} bags in stock. Filter by racket bag, backpack or bag and by brand; prices already include the 10% PADELPT discount.')),
        dict(path='padelproshop-discount-code/', cat='rackets',
             title='PadelPROShop Discount Code 2026: PADELPT – 10% Off Everything',
             desc='Working PadelPROShop discount code: PADELPT gives 10% off everything, including sale items and Cyber Week deals. How to use it, plus today\'s best padel deals.',
             h1='PadelPROShop discount code: PADELPT, 10% off everything',
             lede='The code works on every product, including items already on sale. Use any Buy now button below and it is applied automatically, or type PADELPT at checkout.',
             intro=intro('How the PadelPROShop code works', 'Code PADELPT takes 10% off your whole order at padelproshop.com: rackets, shoes, clothing, balls and accessories, sale items included. Below are today\'s rackets with the code already worked out.')),
    ]


def main():
    preview = '--preview' in sys.argv
    tpl = open(P('templates', 'index.html'), encoding='utf-8').read()
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    for pg in pages(cat):
        if preview and pg['path']: continue
        root = '' if preview else '/'
        href = (lambda p: f'#{p}') if preview else (lambda p: '/' + p)
        rep = {
            'CAT': pg['cat'], 'SITE': '0' if preview else '1',
            'TITLE': html.escape(pg['title']), 'DESC': html.escape(pg['desc']), 'CANON': f"{URL}/{pg['path']}",
            'H1': html.escape(pg['h1']), 'LEDE': html.escape(pg['lede']), 'INTRO': pg['intro'], 'ROOT': root,
            'HREF_home': '#' if preview else '/', 'HREF_rackets': '#rackets' if preview else '/',
            'HREF_shoes': '#shoes' if preview else '/padel-shoes/', 'HREF_bags': '#bags' if preview else '/padel-bags/',
            'HREF_code': '#code' if preview else '/padelproshop-discount-code/',
        }
        out = tpl
        for k, v in rep.items(): out = out.replace('{{' + k + '}}', v)
        assert '{{' not in out, 'campo por preencher'
        d = P('site', pg['path']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
    if not preview:
        today = datetime.date.today().isoformat()
        urls = ''.join(f'<url><loc>{URL}/{pg["path"]}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq></url>' for pg in pages(cat))
        open(P('site', 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        open(P('site', 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
        open(P('site', 'CNAME'), 'w').write(DOMAIN + '\n')
        open(P('site', '.nojekyll'), 'w').write('')
    print('páginas geradas', 'pré-visualização' if preview else 'site')


if __name__ == '__main__':
    main()
