"""Páginas por marca: site/<marca>-padel-rackets/ e o índice site/padel-racket-brands/.

Listam em HTML (links que o Google segue) todas as raquetes da marca em stock, com preço com o código,
as mais vendidas em destaque e as que estão esgotadas no fim. Chamado por paginas.py depois de guias.build.
"""
import html, os, re, shutil
import produtos as pr
import guias as gu

E = html.escape
MIN = 5   # marcas com pelo menos isto em stock


def slug(b):
    return re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-')


def path(b):
    return f'{slug(b)}-padel-rackets/'


def brands(cat):
    from collections import Counter
    c = Counter(r['brand'] for r in cat['rackets'] if r['available'] and not gu.JR.search(r['name']))
    return [b for b, n in c.most_common() if n >= MIN]


def tile(r):
    img = r.get('imgLocal') or r.get('img') or ''
    w = gu.wt(r)
    meta = ' · '.join(x for x in [r.get('level'), r.get('shape'), w] if x)
    was = f'<s>{pr.eur(r["rrp"])}</s>' if r['rrp'] > r['priceCode'] else ''
    return (f'<a class="tl" href="/{pr.path_of(r)}"><span class="ti"><img src="{E(img)}" alt="{E(r["name"])}" loading="lazy"></span>'
            f'<b>{E(r["name"])}</b><small>{E(meta)}</small><span class="tp">{was}<em>{pr.eur(r["priceCode"])}</em></span></a>')


CSS = '''
.tls{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin:10px 0 20px}
.tl{display:flex;flex-direction:column;gap:4px;background:#fff;border:1px solid #dde3ea;border-radius:14px;padding:12px;text-decoration:none}.tl:hover{border-color:#0f1b2d}
.ti{display:grid;place-items:center;height:150px}.ti img{max-width:100%;max-height:100%;object-fit:contain}
.tl b{font-size:14px;line-height:1.3}.tl small{color:#5b6b7c;font-size:12.5px}.tp{display:flex;gap:6px;align-items:baseline;margin-top:auto}.tp s{color:#5b6b7c;font-size:12.5px}.tp em{font-style:normal;font-weight:800;font-size:16px}
.oosl{columns:2;font-size:14px;padding-left:18px}.oosl a{color:#5b6b7c}
@media(max-width:760px){.tls{grid-template-columns:repeat(2,minmax(0,1fr))}.ti{height:120px}.oosl{columns:1}}
'''


def build(cat):
    gu.CSS_EXTRA = CSS
    R = [r for r in cat['rackets'] if not gu.JR.search(r['name'])]
    yr = gu.season()
    out_paths = []
    bl = brands(cat)
    rows = []
    for b in bl:
        A = [r for r in R if r['brand'] == b and r['available']]
        O = [r for r in R if r['brand'] == b and not r['available']]
        A.sort(key=lambda r: (r.get('rank') or 9999, r['priceCode']))
        top = gu.pick(A, lambda r: (gu.sc(r, 'Power') + gu.sc(r, 'Control') + gu.sc(r, 'Comfort')) / 3, 3)
        lo, hi = min(r['priceCode'] for r in A), max(r['priceCode'] for r in A)
        from collections import Counter
        lv = Counter(r.get('level') for r in A if r.get('level'))
        sh = Counter(r.get('shape') for r in A if r.get('shape'))
        lv_txt = ', '.join(f'{n} {k.lower()}' for k, n in lv.most_common())
        sh_txt = sh.most_common(1)[0][0].lower() if sh else ''
        sale = sum(1 for r in A if r['rrp'] > r['price'])
        body = (f'<p class="lede">{len(A)} {E(b)} padel rackets in stock at PadelPROShop today, from {pr.eur(lo)} to {pr.eur(hi)} with our 10% code. '
                f'By level: {E(lv_txt)}. The most common shape is {E(sh_txt)}{(", and all of them are on sale right now" if sale == len(A) else f", and {sale} are on sale right now") if sale else ""}.</p>{gu.COUPON}'
                f'<h2>Our top {E(b)} picks</h2>' + ''.join(gu.item(i + 1, r, 'Top pick' if i == 0 else '', ('Power', 'Control', 'Comfort')) for i, r in enumerate(top)) +
                f'<h2>All {E(b)} rackets in stock</h2><p>Sorted by what sells most at PadelPROShop. Prices include code {pr.CODE}.</p>'
                f'<div class="tls">{"".join(tile(r) for r in A)}</div>')
        if O:
            body += (f'<h2>Out of stock right now</h2><ul class="oosl">' +
                     ''.join(f'<li><a href="/{pr.path_of(r)}">{E(r["name"])}</a></li>' for r in sorted(O, key=lambda r: r['name'])) + '</ul>')
        body += ('<section><h2>Other brands</h2><div class="gl">' +
                 ''.join(f'<a href="/{path(x)}"><b>{E(x)} padel rackets</b></a>' for x in bl if x != b) + '</div></section>')
        qa = [(f'What is the best {b} padel racket?', f'It depends on your level and style. Our top pick today is the {top[0]["name"]}; the list above shows every {b} racket in stock with specs, scores and prices.'),
              (f'Does code {pr.CODE} work on {b} rackets?', f'Yes. {pr.CODE} takes 10% off every {b} racket at PadelPROShop, including those already on sale.'),
              (f'How many {b} padel rackets are available?', f'{len(A)} {b} rackets are in stock today, from {pr.eur(lo)} to {pr.eur(hi)} with the code. The list is updated every morning.')]
        g = dict(path=path(b), title=f'{b} Padel Rackets {yr}: {len(A)} Models + 10% Code',
                 desc=f'All {len(A)} {b} padel rackets in stock at PadelPROShop, from {pr.eur(lo)} with code {pr.CODE}. Specs, scores, price history and our top picks, updated daily.',
                 h1=f'{b} padel rackets', body=body + gu.faq_html(qa), ld=[gu.list_ld(f'{b} padel rackets', A[:30]), gu.faq_ld(qa)])
        rows.append((b, len(A), lo))
        _write(g, [('padelcoupon', '/'), ('Brands', '/padel-racket-brands/')])
        out_paths.append(g['path'])
    body = ('<p class="lede">Every padel racket brand at PadelPROShop with at least a few models in stock, with prices including our 10% code.</p>' + gu.COUPON +
            '<div class="gl">' + ''.join(f'<a href="/{path(b)}"><b>{E(b)} padel rackets</b><span>{n} in stock · from {pr.eur(lo)}</span></a>' for b, n, lo in rows) + '</div>')
    g = dict(path='padel-racket-brands/', title=f'Padel Racket Brands {yr}: Compare Every Brand + 10% Code',
             desc='Bullpadel, adidas, Nox, Head, Siux, Babolat and more: every padel racket brand at PadelPROShop with models in stock and prices including 10% code PADELPT.',
             h1='Padel racket brands', body=body, ld=[])
    _write(g, [('padelcoupon', '/')])
    out_paths.append(g['path'])
    return out_paths, bl


def _write(g, crumbs):
    out = os.path.join(pr.BASE, 'site', g['path'])
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(gu.shell(g['path'], g['title'], g['desc'], g['h1'], g['body'], g['ld'], crumbs))
