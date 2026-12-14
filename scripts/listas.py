"""Listas "melhor X para Y até Z €" (raquetes, sapatilhas, sacos), refeitas todas as manhãs.

Cada página: introdução com números do dia, escolhas rápidas, lista ordenada (até 10), como escolhemos,
ligações para as listas vizinhas e perguntas frequentes. Só entra no Google (sitemap) se tiver pelo menos
MIN produtos em stock; com menos fica publicada mas com noindex, para não dar 404 a quem já a conhecia.
Chamado por paginas.py antes de guias.build: build(cat) -> (caminhos indexáveis, todas as páginas).
"""
import datetime, html, os, re, shutil
import produtos as pr
import guias as gu

E = html.escape
MIN = 6
N = 10
PRICES = (50, 100, 150, 200)
LEVELS = {'Beginner': ('beginners', 'beginners', 'beginner'), 'Intermediate': ('intermediate-players', 'intermediate players', 'intermediate'),
          'Advanced': ('advanced-players', 'advanced players', 'advanced')}
STYLES = {'Control': ('control', 'control'), 'Power': ('power', 'power (attack)'), 'All-round': ('all-round', 'all-round')}
AXIS = {'Control': ('Control', 'Comfort', 'Handling'), 'Power': ('Power', 'Spin', 'Control'), 'All-round': ('Power', 'Control', 'Comfort')}

STYLE_TXT = {
    'Control': 'Control rackets are usually round or soft teardrops with a low or medium balance: the sweet spot is big and low, so the ball goes where you aim even when you are not perfectly placed. They suit players who build points from the back and win with placement rather than smashes.',
    'Power': 'Power (attack) rackets are usually diamond or hard teardrops with a high balance: the weight sits in the head, so smashes, viboras and volleys at the net come out faster. They are less forgiving off-centre and ask more of the arm.',
    'All-round': 'All-round rackets, usually teardrops with a medium balance, sit between control and power: comfortable enough to defend and with enough punch to finish points. A safe choice if you have not settled on a playing style yet.',
}
LEVEL_TXT = {
    'Beginner': 'For beginners, forgiveness and comfort matter far more than raw power: a soft core, a large sweet spot and a moderate weight help you learn the shots without tiring the arm.',
    'Intermediate': 'Intermediate players who play every week get the most from carbon or hybrid faces and a racket that matches their style, without paying for pro-level stiffness.',
    'Advanced': 'Advanced players can choose purely by style: stiffer cores and carbon faces give precision and power, if your technique can make the most of them.',
}
PRICE_TXT = {
    50: 'Under €50 you will find entry-level models: perfect to start, not built for years of intensive play.',
    100: 'Under €100 you get solid beginner and intermediate rackets, and often last season\'s mid-range models on sale.',
    150: 'Between €100 and €150 is the sweet spot for value: carbon faces and previous-season top models often land here once discounted.',
    200: 'Up to €200 opens the door to many of last year\'s professional rackets, which change little from one season to the next.',
}
SHAPE_TXT = {'Round': 'Round rackets have the largest, lowest sweet spot: the most forgiving shape, ideal for control and for beginners.',
             'Teardrop': 'Teardrop rackets balance power and control, with a medium sweet spot: the most versatile shape.',
             'Diamond': 'Diamond rackets carry the weight in the head for maximum power on smashes, with a smaller, higher sweet spot.'}


SMALL = {'for', 'under', 'and', 'in', 'of', 'to', 'by', 'with'}


def tc(t):
    return ' '.join(w if w.lower() in SMALL and i else w[:1].upper() + w[1:] for i, w in enumerate(t.split(' ')))


def month():
    return datetime.date.today().strftime('%B %Y')


def lvl_ok(r):
    return r['available'] and not gu.JR.search(r['name'])


def eurk(v):
    return f'€{v:g}'


# ------------------------------------------------------------------ definição das páginas de raquetes
def racket_pages(R):
    A = [r for r in R if lvl_ok(r)]
    pages = []

    def add(slug, h1, title, lede, pool, score, axes, why, faq_extra=(), group='', tags=()):
        pages.append(dict(kind='rackets', slug=slug, h1=h1, title=title, lede=lede, pool=pool, score=score, axes=axes, why=why, faq=list(faq_extra), group=group, tags=set(tags)))

    def mix(axes):
        a, b, c = axes
        return lambda r: gu.sc(r, a) * 1.0 + gu.sc(r, b) * .45 + gu.sc(r, c) * .25

    # estilo x nível
    for st, (ss, sn) in STYLES.items():
        for lv, (ls, ln, lw) in LEVELS.items():
            pool = [r for r in A if r.get('style') == st and r.get('level') == lv]
            add(f'best-{ss}-padel-rackets-for-{ls}', f'Best {sn} padel rackets for {ln}',
                f'Best {sn.replace(" (attack)", "")} Padel Rackets for {ln.title()} ({month()})',
                f'{STYLE_TXT[st]} {LEVEL_TXT[lv]}', pool, mix(AXIS[st]), AXIS[st], (st, lv), group='style-level', tags=(st, lv))
    # estilo x preço
    for st, (ss, sn) in STYLES.items():
        for p in PRICES:
            pool = [r for r in A if r.get('style') == st and r['priceCode'] <= p]
            add(f'best-{ss}-padel-rackets-under-{p}', f'Best {sn} padel rackets under {eurk(p)}',
                f'Best {sn.replace(" (attack)", "")} Padel Rackets Under €{p} ({month()})',
                f'{STYLE_TXT[st]} {PRICE_TXT[p]}', pool, lambda r, a=AXIS[st]: mix(a)(r) + gu.sc(r, 'Value') * .35, AXIS[st], (st, None), group='style-price', tags=(st, p))
    # nível x preço
    for lv, (ls, ln, lw) in LEVELS.items():
        for p in PRICES:
            pool = [r for r in A if r.get('level') == lv and r['priceCode'] <= p]
            ax = ('Comfort', 'Control', 'Value') if lv == 'Beginner' else ('Power', 'Control', 'Comfort')
            add(f'best-padel-rackets-for-{ls}-under-{p}', f'Best padel rackets for {ln} under {eurk(p)}',
                f'Best Padel Rackets for {ln.title()} Under €{p} ({month()})',
                f'{LEVEL_TXT[lv]} {PRICE_TXT[p]}', pool, lambda r, a=ax: mix(a)(r) + gu.sc(r, 'Value') * .35, ax, (None, lv), group='level-price', tags=(lv, p))
    # all-round sem limite (controlo e potência sem limite já existem nos tops)
    add('best-all-round-padel-rackets', 'Best all-round padel rackets', f'Best All-Round Padel Rackets ({month()}): Top {N} in Stock',
        STYLE_TXT['All-round'], [r for r in A if r.get('style') == 'All-round'], mix(AXIS['All-round']), AXIS['All-round'], ('All-round', None), group='style', tags=('All-round',))
    # preço (só os que ainda não existem nos tops)
    pool = [r for r in A if r['priceCode'] <= 50]
    add('best-padel-rackets-under-50', 'Best padel rackets under €50', f'Best Padel Rackets Under €50 ({month()})', PRICE_TXT[50], pool,
        lambda r: (gu.sc(r, 'Control') + gu.sc(r, 'Comfort')) / 2 + gu.sc(r, 'Value') * .4, ('Comfort', 'Control', 'Value'), (None, None), group='price', tags=(50,))
    # formato
    for sh in ('Round', 'Teardrop', 'Diamond'):
        pool = [r for r in A if r.get('shape') == sh]
        ax = {'Round': ('Control', 'Comfort', 'Handling'), 'Teardrop': ('Power', 'Control', 'Comfort'), 'Diamond': ('Power', 'Spin', 'Control')}[sh]
        add(f'best-{sh.lower()}-padel-rackets', f'Best {sh.lower()} padel rackets', f'Best {sh} Padel Rackets ({month()}): Top {N} in Stock',
            SHAPE_TXT[sh], pool, mix(ax), ax, (None, None), group='shape', tags=(sh,))
    # toque e materiais
    feel = {'Soft': ('soft', 'Soft rackets (soft EVA or foam cores) absorb vibration and give the ball an easy exit at low speed: comfortable, forgiving and kind to the arm.', ('Comfort', 'Control', 'Handling')),
            'Hard': ('hard', 'Hard rackets (hard EVA cores) give precision and power on fast balls, but pass more vibration to the arm and need a faster swing at low speed.', ('Power', 'Control', 'Spin'))}
    for f, (fs, txt, ax) in feel.items():
        add(f'best-{fs}-padel-rackets', f'Best {fs} padel rackets', f'Best {f} Padel Rackets ({month()}): Top {N} in Stock', txt,
            [r for r in A if r.get('feel') == f], mix(ax), ax, (None, None), group='feel', tags=(f,))
    mats = {'carbon': ('Carbon', 'Aluminised carbon'), 'fibreglass': ('Fibreglass',)}
    mtxt = {'carbon': 'Carbon faces (3K, 12K, 18K…) are stiffer and more precise, with a drier feel and more power on fast balls.',
            'fibreglass': 'Fibreglass faces are softer and more flexible: more ball exit at low speed, more comfort and usually a lower price.'}
    for m, fv in mats.items():
        ax = ('Power', 'Control', 'Spin') if m == 'carbon' else ('Comfort', 'Control', 'Value')
        add(f'best-{m}-padel-rackets', f'Best {m} padel rackets', f'Best {m.title()} Padel Rackets ({month()}): Top {N} in Stock', mtxt[m],
            [r for r in A if r.get('faces') in fv], mix(ax), ax, (None, None), group='material', tags=(m,))
    return pages


# ------------------------------------------------------------------ sapatilhas e sacos
def product_pages(P):
    S = [p for p in P if p['available'] and p['cat'] == 'shoes']
    B = [p for p in P if p['available'] and p['cat'] == 'bags']
    pages = []

    def add(slug, h1, title, lede, pool, group, tags=()):
        pages.append(dict(kind='other', slug=slug, h1=h1, title=title, lede=lede, pool=pool, group=group, tags=set(tags)))
    st = 'Look for a herringbone (spiga) sole for most artificial-grass courts, an omni sole for sandier courts, a reinforced toe if you drag your foot and half a size up if you are between sizes.'
    for p in (50, 100, 150):
        add(f'best-padel-shoes-under-{p}', f'Best padel shoes under {eurk(p)}', f'Best Padel Shoes Under €{p} ({month()})',
            f'The padel shoes under {eurk(p)} with code PADELPT that sell best at PadelPROShop, with sizes in stock. {st}', [x for x in S if x['priceCode'] <= p], 'shoes-price', (p,))
    for sub, word in (('Men', "men's"), ('Women', "women's")):
        for p in (50, 100):
            add(f'best-{word.replace(chr(39), "")}-padel-shoes-under-{p}', f'Best {word} padel shoes under {eurk(p)}', f'Best {word} Padel Shoes Under €{p} ({month()})',
                f'The {word} padel shoes under {eurk(p)} with our code, ranked by what sells most and sizes in stock. {st}',
                [x for x in S if x.get('sub') in (sub, 'Unisex') and x['priceCode'] <= p], 'shoes-sub', (sub, p))
    for sub, word in (('Men', "men's"), ('Women', "women's")):
        add(f'best-{word.replace(chr(39), "")}-padel-shoes', f'Best {word} padel shoes', f'Best {word} Padel Shoes ({month()}): Top {N} in Stock',
            f'The best-selling {word} padel shoes at PadelPROShop at any price, with sizes in stock and today\'s discount with our code. {st}',
            [x for x in S if x.get('sub') in (sub, 'Unisex')], 'shoes-sub', (sub,))
    add('best-padel-shoes-for-beginners', 'Best padel shoes for beginners', f'Best Padel Shoes for Beginners ({month()})',
        'When you start, you do not need the top model: a comfortable, well-cushioned shoe with a herringbone sole and good grip is enough, and you save for the racket. These are the best-selling options under €80 with our code. ' + st,
        [x for x in S if x['priceCode'] <= 80], 'shoes-level')
    from collections import Counter
    for b, n in Counter(x['brand'] for x in S).most_common():
        if n < MIN: continue
        bn = re.sub(r'\s+padel$', '', b, flags=re.I)
        add(f'best-{re.sub(r"[^a-z0-9]+", "-", bn.lower()).strip("-")}-padel-shoes', f'Best {bn} padel shoes', f'Best {bn} Padel Shoes ({month()}): {n} Models in Stock',
            f'Every {bn} padel shoe in stock at PadelPROShop, ranked by what sells most, sizes available and today\'s discount with our code. {st}', [x for x in S if x['brand'] == b], 'shoes-brand', (b,))
    bt = 'A racket bag (paletero) carries two or three rackets plus shoes and clothes, usually with a thermal pocket; a backpack is lighter and easier to carry by bike or on public transport.'
    for p in (50, 100):
        add(f'best-padel-bags-under-{p}', f'Best padel bags under {eurk(p)}', f'Best Padel Bags Under €{p} ({month()})',
            f'The padel bags and backpacks under {eurk(p)} with our code that sell best at PadelPROShop. {bt}', [x for x in B if x['priceCode'] <= p], 'bags-price', (p,))
    add('best-padel-backpacks', 'Best padel backpacks', f'Best Padel Backpacks ({month()})', 'Padel backpacks hold one or two rackets plus your kit and are the easiest to carry around town. ' + bt,
        [x for x in B if x.get('sub') == 'Backpack'], 'bags-type')
    add('best-padel-racket-bags', 'Best padel racket bags', f'Best Padel Racket Bags ({month()})', 'Racket bags (paleteros) carry two or three rackets, shoes and clothes, most with a thermal pocket that protects the rackets from heat. ' + bt,
        [x for x in B if x.get('sub') == 'Racket bag'], 'bags-type')
    return pages


def other_order(pool):
    out, seen = [], set()
    def fam(x):
        return ' '.join(re.sub(r'\b(20\d\d|black|white|blue|red|pink|green|grey|gray|navy|lilac|yellow|orange|purple|silver|gold|men|women|junior)\b', ' ',
                               re.sub(r'^(padel )?(shoes|bag|backpack) ', '', x['name'].lower())).split()[:3])
    key = lambda x: -(gu.popularity(x) + gu.off(x) / 15 + min(len(x.get('sizes') or []), 8) / 4)
    for x in sorted([x for x in pool if x['cat'] != 'shoes' or len(x.get('sizes') or []) >= 2] or pool, key=key):
        if fam(x) in seen: continue
        seen.add(fam(x)); out.append(x)
        if len(out) == N: break
    return out


# ------------------------------------------------------------------ página
def related(pg, pages):
    """Listas vizinhas: mesmo grupo, ou que partilham estilo/nível/preço."""
    sc = []
    for q in pages:
        if q is pg or not q.get('indexed'): continue
        s = len(pg['tags'] & q['tags']) * 2 + (1 if q['group'] == pg['group'] else 0)
        if q['kind'] != pg['kind']: s -= 3
        if s > 0: sc.append((s, q))
    sc.sort(key=lambda t: -t[0])
    return [q for _, q in sc[:8]]


def body(pg, picks, pages):
    pool = pg['pool']
    lo, hi = min(x['priceCode'] for x in pool), max(x['priceCode'] for x in pool)
    noun = 'rackets' if pg['kind'] == 'rackets' else ('shoes' if 'shoes' in pg['slug'] else 'bags')
    h = (f'<p class="lede">{len(pool)} {noun} match this today at PadelPROShop, from {pr.eur(lo)} to {pr.eur(hi)} with our 10% code. '
         f'Here are the {len(picks)} we would look at first.</p>'
         f'<div class="prose"><p>{E(pg["lede"])}</p></div>'
         f'<h2>Quick picks</h2>{gu.quick([("#" + str(i + 1), r) for i, r in enumerate(picks[:4])])}{gu.COUPON}')
    if pg['kind'] == 'rackets':
        h += ''.join(gu.item(i + 1, r, 'Top pick' if i == 0 else '', pg['axes']) for i, r in enumerate(picks)) + gu.HOW
    else:
        h += ''.join(gu.item(i + 1, x, 'Top pick' if i == 0 else '') for i, x in enumerate(picks))
        h += ('<div class="how"><b>How we pick</b><p>We rank every product in stock at PadelPROShop that fits this list by how well it sells, '
              'the sizes still available and today\'s discount, and keep one colour per model. The list is rebuilt every morning.</p></div>')
    rel = related(pg, pages)
    if rel:
        h += '<section><h2>Related lists</h2><div class="gl">' + ''.join(f'<a href="/{q["slug"]}/"><b>{E(q["h1"])}</b><span>{len(q["pool"])} in stock</span></a>' for q in rel) + '</div></section>'
    return h


def faq(pg, picks):
    pool = pg['pool']
    top = picks[0]['name']
    lo = min(x['priceCode'] for x in pool)
    what = pg['h1'][0].lower() + pg['h1'][1:]
    qa = [(f'What are the {what}?',
           f'Our top pick today is the {top}. The list above ranks the {len(picks)} best options in stock, and is updated every morning with the latest prices.'),
          (f'How much do they cost?', f'Today they start at {pr.eur(lo)} with code {pr.CODE}, which takes an extra 10% off at PadelPROShop, including products already on sale.'),
          ('How often is this list updated?', 'Every morning. Prices, discounts and stock come from PadelPROShop, so products that go out of stock or rise above the price limit drop out the next day.')]
    return qa


def build(cat):
    R = cat['rackets']
    gu.init_avg(R)
    pages = racket_pages(R) + product_pages(cat.get('products', []))
    # listas repetidas: o mesmo conjunto de produtos que outra lista (ex.: "iniciação até 200 €" = todas as de iniciação)
    A = [r for r in R if lvl_ok(r)]
    base = {}
    for st in STYLES: base[frozenset(r['id'] for r in A if r.get('style') == st)] = st
    for lv in LEVELS: base[frozenset(r['id'] for r in A if r.get('level') == lv)] = lv
    P = [x for x in cat.get('products', []) if x['available']]
    base[frozenset(x['id'] for x in P if x['cat'] == 'shoes')] = 'shoes'
    base[frozenset(x['id'] for x in P if x['cat'] == 'bags')] = 'bags'
    seen = set(base)
    for pg in pages:
        ids = frozenset(x['id'] for x in pg['pool'])
        near = any(len(ids) >= .95 * len(b) and ids <= b for b in base)   # quase o total (ex.: sapatilhas até 150 €)
        pg['dup'] = 'under' in pg['slug'] and (ids in seen or near)
        seen.add(ids)
    for pg in pages:
        pg['picks'] = gu.pick(pg['pool'], pg['score'], N) if pg['kind'] == 'rackets' else other_order(pg['pool'])
        pg['indexed'] = len(pg['pool']) >= MIN and len(pg['picks']) >= 3 and not pg['dup']
    # páginas de listas que deixaram de existir (slug mudou): apaga-as
    man = os.path.join(pr.BASE, 'site', 'listas.json')
    old = set(__import__('json').load(open(man))) if os.path.exists(man) else set()
    for slug in old - {pg['slug'] for pg in pages}:
        shutil.rmtree(os.path.join(pr.BASE, 'site', slug), ignore_errors=True)
    __import__('json').dump(sorted(pg['slug'] for pg in pages), open(man, 'w'))
    indexed, all_paths = [], []
    for pg in pages:
        pg['title'] = tc(pg['title'])
        path = pg['slug'] + '/'
        out = os.path.join(pr.BASE, 'site', path)
        shutil.rmtree(out, ignore_errors=True)
        if not pg['pool'] or pg['dup']:
            continue
        os.makedirs(out)
        picks = pg['picks']
        qa = faq(pg, picks)
        b = body(pg, picks, pages) + gu.faq_html(qa)
        if not pg['indexed']:
            b = '<p class="lede">Only a few products match this list in stock right now. Have a look at the related lists below, or check back in a few days.</p>' + b
        desc = (f'{pg["h1"]}: {len(pg["pool"])} in stock today, ranked with specs, scores and prices including 10% code {pr.CODE}. Updated every morning.')
        crumbs = [('padelcoupon', '/'), ('Guides', '/guides/')]
        html_ = gu.shell(path, pg['title'], desc, pg['h1'], b, [gu.list_ld(pg['h1'], picks), gu.faq_ld(qa)], crumbs)
        if not pg['indexed']:
            html_ = html_.replace('<meta name="description"', '<meta name="robots" content="noindex,follow">\n<meta name="description"', 1)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html_)
        all_paths.append(path)
        if pg['indexed']:
            indexed.append(path)
    global LINKS
    LINKS = [(pg['slug'] + '/', pg['h1'], pg['group'], len(pg['pool'])) for pg in pages if pg['indexed']]
    print('listas:', len(indexed), 'no Google,', len(all_paths) - len(indexed), 'com poucos produtos (noindex)')
    return indexed, all_paths


LINKS = []
