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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codigo
import produtos
import guias
import marcas
import listas
import jogadores

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
DOMAIN = 'padelcoupon.com'
INDEXNOW = '3a1d568c802b0b41fc17816a018fefee'
URL = f'https://{DOMAIN}'


def intro(h, text):
    return f'<div class="intro"><h2>{h}</h2><p>{text}</p></div>'


def eur(x):
    return f'€{x:,.2f}'


# Rankings: páginas "best padel rackets ..." geradas a partir do catálogo, ordenadas pelos mais vendidos da loja
RANKINGS = [
    dict(slug='best-padel-rackets-under-100', name='under €100', short='Under €100', test=lambda r: r['priceCode'] <= 100, preset={'price': 100},
         lead='Best-selling padel rackets that cost €100 or less with our discount code.'),
    dict(slug='best-padel-rackets-under-150', name='under €150', short='Under €150', test=lambda r: r['priceCode'] <= 150, preset={'price': 150},
         lead='Best-selling padel rackets that cost €150 or less with our discount code.'),
    dict(slug='best-padel-rackets-under-200', name='under €200', short='Under €200', test=lambda r: r['priceCode'] <= 200, preset={'price': 200},
         lead='Best-selling padel rackets that cost €200 or less with our discount code.'),
    dict(slug='best-padel-rackets-for-beginners', name='for beginners', short='Beginners', test=lambda r: r['level'] == 'Beginner', preset={'level': ['Beginner']},
         lead='Forgiving, comfortable rackets made for players who are starting out.'),
    dict(slug='best-padel-rackets-for-intermediate-players', name='for intermediate players', short='Intermediate', test=lambda r: r['level'] == 'Intermediate', preset={'level': ['Intermediate']},
         lead='Rackets for players who already have a solid game and want more from their racket.'),
    dict(slug='best-padel-rackets-for-advanced-players', name='for advanced players', short='Advanced', test=lambda r: r['level'] == 'Advanced', preset={'level': ['Advanced']},
         lead='Stiffer, more demanding rackets for advanced and competition players.'),
    dict(slug='best-control-padel-rackets', name='for control', h='Best control padel rackets', short='Control', test=lambda r: r['style'] == 'Control', preset={'style': ['Control']},
         lead='Round rackets with a large sweet spot, for players who build the point and defend well.'),
    dict(slug='best-power-padel-rackets', name='for power', h='Best power padel rackets', short='Power', test=lambda r: r['style'] == 'Power', preset={'style': ['Power']},
         lead='Diamond-shaped, head-heavy rackets for players who finish points at the net.'),
    dict(slug='best-lightweight-padel-rackets', name='lightweight', h='Best lightweight padel rackets', short='Lightweight', test=lambda r: r['weightMin'] is not None and r['weightMin'] <= 355, preset={'wmax': 355},
         lead='Rackets that can weigh 355 g or less: easier on the arm and quicker in fast exchanges.'),
]


def ranked(cat, test, n=10):
    L = [r for r in cat['rackets'] if r['available'] and test(r)]
    L.sort(key=lambda r: (r.get('rank') if r.get('rank') is not None else 10**6, -((r['rrp'] - r['price']) / r['rrp'] if r['rrp'] else 0)))
    return L[:n], len([r for r in cat['rackets'] if r['available'] and test(r)])


def toplist(cat, rk, month):
    top, total = ranked(cat, rk['test'])
    rows = []
    for i, r in enumerate(top, 1):
        meta = ' · '.join(x for x in [r['level'], r['shape'], r['style'] and f"{r['style']}{' (est.)' if (r['src'].get('style') or '').startswith('deduced') else ''}",
                                      r['weightMin'] and (f"{r['weightMin']} g" if r['weightMin'] == r['weightMax'] else f"{r['weightMin']}–{r['weightMax']} g")] if x)
        was = f'<s>{eur(r["rrp"])}</s> ' if r['rrp'] > r['priceCode'] else ''
        rows.append(f'<li><a class="tn" href="/{produtos.path_of(r)}"><span class="tr-n">{i}</span><span class="tr-t"><b>{html.escape(r["name"])}</b>'
                    f'<small>{html.escape(r["brand"])} · {html.escape(meta)}</small></span><span class="tr-p">{was}<b>{eur(r["priceCode"])}</b></span></a>'
                    f'<a class="btn buy" href="{html.escape(r["buy"])}" target="_blank" rel="noopener">View deal</a></li>')
    head = f'Top {len(top)} ' + (rk['h'][5:] if rk.get('h') else f'padel rackets {rk["name"]}')
    return (f'<div class="intro rank"><h2>{html.escape(head)} – {month}</h2>'
            f'<p>{html.escape(rk["lead"])} Ordered by what sells most at PadelPROShop right now; {total} rackets in stock match. '
            f'Prices include our discount code and are checked every day.</p><ol class="toplist">{"".join(rows)}</ol></div>')


def ranklinks(current=''):
    return ''.join(f'<a href="/{rk["slug"]}/"{" aria-current=\"page\"" if rk["slug"] == current else ""}>{html.escape(rk["short"])}</a>' for rk in RANKINGS)


def pages(cat):
    n_r = sum(r['available'] for r in cat['rackets'])
    prods = cat.get('products', [])
    n_s = sum(p['available'] for p in prods if p['cat'] == 'shoes')
    n_b = sum(p['available'] for p in prods if p['cat'] == 'bags')
    month = datetime.date.today().strftime('%B %Y')
    ranks = [dict(path=f"{rk['slug']}/", cat='rackets',
                  title=f"{(rk.get('h') or 'Best padel rackets ' + rk['name']).title().replace('For ', 'for ').replace('Under ', 'under ')} ({month}) + 10% Code",
                  desc=f"The best-selling padel rackets {rk['name']} right now, with specs, scores and today's prices including our 10% discount code PADELPT.",
                  h1=rk.get('h') or f"Best padel rackets {rk['name']}",
                  lede=f"{rk['lead']}|| Compare them side by side and save money with our discount code.",
                  intro=toplist(cat, rk, month), preset=rk['preset'], slug=rk['slug']) for rk in RANKINGS]
    return [
        dict(path='', cat='rackets',
             title='Compare Padel Rackets & Prices – 10% Off at PadelPROShop',
             desc=f'Compare {n_r} padel rackets in stock by price, level, shape and weight, with specs, scores and price history. Prices include 10% off with code PADELPT.',
             h1='Find your racket|and save money',
             lede='Compare rackets, see today\'s real discounts and pay less with our code.|| You\'ll also find the best deals on padel shoes and bags.',
             intro=''),
        dict(path='padel-shoes/', cat='shoes',
             title='Padel Shoes Deals + 10% Discount Code PADELPT | padelcoupon',
             desc=f'Compare {n_s} padel shoes in stock from Asics, Bullpadel, Head, adidas and more. Filter by size and gender and save an extra 10% with code PADELPT.',
             h1='Find your padel shoes|and save money',
             lede='Padel shoes in your size from the top brands, with an extra 10% off.|| See which ones are on sale today and get the discount at checkout with code PADELPT.',
             intro=intro('Padel shoes', f'{n_s} pairs in stock. Choose your gender and EU size to see only the shoes you can actually order; prices already include the 10% PADELPT discount.')),
        dict(path='padel-bags/', cat='bags',
             title='Padel Racket Bags & Backpacks Deals + 10% Discount Code | padelcoupon',
             desc=f'Compare {n_b} padel racket bags, backpacks and bags in stock. See today\'s deals and save an extra 10% with discount code PADELPT.',
             h1='Find your padel bag|and save money',
             lede='Racket bags and backpacks from the best padel brands, with an extra 10% off.|| Sale prices are updated every morning and code PADELPT is applied at checkout.',
             intro=intro('Padel bags', f'{n_b} bags in stock. Filter by racket bag, backpack or bag and by brand; prices already include the 10% PADELPT discount.')),
        dict(path='padelproshop-discount-code/', cat='rackets',
             title=f"PadelPROShop Discount Code ({month}): PADELPT – 10% Off",
             desc='Working PadelPROShop discount code: PADELPT gives 10% off everything, including sale items and Cyber Week deals. How to use it, plus today\'s best padel deals.',
             h1='PadelPROShop discount code: PADELPT',
             lede='The code works on every product, including items already on sale.|| Use any View deal button below and it is applied automatically, or type PADELPT at checkout.',
             intro=intro('How the PadelPROShop code works', 'Code PADELPT takes 10% off your whole order at padelproshop.com: rackets, shoes, clothing, balls and accessories, sale items included. Below are today\'s rackets with the code already worked out.')),
    ] + ranks


SITELD = ('<script type="application/ld+json">' + json.dumps([
    {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'padelcoupon', 'url': URL + '/'},
    {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'padelcoupon', 'url': URL + '/', 'logo': URL + '/logo.png'}]) + '</script>')
BRANDLINKS = ''


def og_images():
    """Imagem de partilha (1200x630) e logótipo, gerados uma vez."""
    from PIL import Image, ImageDraw, ImageFont
    def font(sz, bold=True):
        for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
            if os.path.exists(f): return ImageFont.truetype(f, sz)
        return ImageFont.load_default(sz)
    im = Image.new('RGB', (1200, 630), '#0f1b2d'); d = ImageDraw.Draw(im)
    d.ellipse((960, -120, 1360, 280), fill='#d4f24a')
    d.text((80, 90), 'padel', font=font(64), fill='white'); w = d.textlength('padel', font=font(64)); d.text((80 + w, 90), 'coupon', font=font(64), fill='#d4f24a')
    d.text((80, 210), 'Compare padel rackets,', font=font(56), fill='white'); d.text((80, 280), 'shoes and bags', font=font(56), fill='white')
    d.rounded_rectangle((80, 410, 700, 520), 22, fill='#d4f24a'); d.text((112, 432), CODE_TXT, font=font(54), fill='#0f1b2d')
    d.text((740, 440), 'at PadelPROShop', font=font(40, False), fill='#c9d3e2')
    im.save(P('site', 'og.png'), optimize=True)
    lg = Image.new('RGB', (512, 512), '#0f1b2d'); d = ImageDraw.Draw(lg); d.ellipse((96, 96, 416, 416), fill='#d4f24a'); d.text((180, 190), 'pc', font=font(130), fill='#0f1b2d')
    lg.save(P('site', 'logo.png'), optimize=True)


CODE_TXT = f'{produtos.CODE} · 10% OFF'


def slim_catalog():
    """catalog.js para o browser sem campos que se reconstroem (url, link de compra, fotos): ~metade do tamanho."""
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    cat['meta']['code'] = produtos.CODE
    for x in cat['rackets'] + cat.get('products', []):
        u = x.get('url') or ''
        if '/en/products/' in u:
            x['h'] = u.split('/en/products/')[1].split('?')[0]
            x.pop('url', None); x.pop('buy', None)
        if x.get('imgLocal') == f"/img/{x['id']}.webp":
            x['il'] = 1; x.pop('imgLocal', None); x.pop('img', None)
    payload = json.dumps(cat, ensure_ascii=False, separators=(',', ':'))
    open(P('site', 'catalog.js'), 'w', encoding='utf-8').write('window.CATALOG=' + payload + ';')
    return len(payload) // 1024


def main():
    global BRANDLINKS
    preview = '--preview' in sys.argv
    tpl = open(P('templates', 'index.html'), encoding='utf-8').read()
    cat = json.load(open(P('site', 'catalog.json'), encoding='utf-8'))
    bl = marcas.brands(cat)
    guias.BRANDS = [(b, marcas.path(b)) for b in bl]
    BRANDLINKS = ''.join(f'<a href="/{marcas.path(b)}">{html.escape(b)}</a>' for b in bl) + '<a href="/padel-racket-brands/">All brands</a>'
    for pg in pages(cat):
        if preview and pg['path']: continue
        root = '' if preview else '/'
        href = (lambda p: f'#{p}') if preview else (lambda p: '/' + p)
        rep = {
            'CAT': pg['cat'], 'SITE': '0' if preview else '1',
            'TITLE': html.escape(pg['title']), 'DESC': html.escape(pg['desc']), 'CANON': f"{URL}/{pg['path']}",
            'H1': html.escape(pg['h1']).replace('|', '<br>'), 'LEDE': html.escape(pg['lede']).replace('||', '<span class="lx">', 1) + ('</span>' if '||' in pg['lede'] else ''), 'INTRO': pg['intro'], 'ROOT': root,
            'HREF_home': '#' if preview else '/', 'HREF_rackets': '#rackets' if preview else '/',
            'HREF_shoes': '#shoes' if preview else '/padel-shoes/', 'HREF_bags': '#bags' if preview else '/padel-bags/',
            'HREF_code': '#code' if preview else '/padelproshop-discount-code/',
            'HEADEXTRA': codigo.hreflangs() if pg['path'] == codigo.EN_PATH and not preview else '',
            'SITELD': SITELD if pg['path'] == '' and not preview else '', 'BRANDLINKS': BRANDLINKS,
            'PRESET': html.escape(json.dumps(pg.get('preset') or {})), 'RANKLINKS': ranklinks(pg.get('slug', '')),
        }
        out = tpl
        for k, v in rep.items(): out = out.replace('{{' + k + '}}', v)
        assert '{{' not in out, 'campo por preencher'
        d = P('site', pg['path']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out)
    if not preview:
        extra = codigo.build(cat)
        prod, changed = produtos.build(cat)
        lp, _ = listas.build(cat)
        extra += lp
        guias.LISTS = listas.LINKS
        extra += jogadores.build(cat)
        extra += guias.build(cat)
        mp, _ = marcas.build(cat)
        extra += mp
        og_images()
        print('catalog.js', slim_catalog(), 'KB')
        today = datetime.date.today().isoformat()
        core = [pg['path'] for pg in pages(cat)] + extra
        urls = ''.join(f'<url><loc>{URL}/{p}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq></url>' for p in core + prod)
        # IndexNow: só as páginas principais e os produtos novos ou com preço alterado hoje
        open(P('site', 'indexnow-urls.txt'), 'w').write(''.join(f'{URL}/{p}\n' for p in core + changed))
        print('produtos', len(prod), 'alterados hoje', len(changed))
        open(P('site', 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        open(P('site', 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
        open(P('site', 'CNAME'), 'w').write(DOMAIN + '\n')
        open(P('site', '.nojekyll'), 'w').write('')
        open(P('site', INDEXNOW + '.txt'), 'w').write(INDEXNOW)  # chave IndexNow (Bing, Yandex, Seznam, Naver)
    if not preview:
        import analytics
        analytics.inject()
    print('páginas geradas', 'pré-visualização' if preview else 'site')


if __name__ == '__main__':
    main()
