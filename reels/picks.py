"""Escolhe as raquetes do dia: em stock, com foto que se recorta bem, sem repetir as dos últimos dias."""
import json, os, re, unicodedata
import cutout, names
HERE = os.path.dirname(os.path.abspath(__file__)); USED = os.path.join(HERE, 'estado.json')
BAD = re.compile(r'junior|\bjr\b|kids|\+|pack|regalo|outlet', re.I)
THEMES = [
    ('Under €150 with PADEL10', lambda r: r['priceCode'] < 150),
    ('The pros’ rackets', lambda r: bool(names.clean(r)['by'])),
    ('2027 rackets', lambda r: r['year'] == '2027'),
    ('Power rackets', lambda r: r['style'] == 'Power'),
    ('Under €100 with PADEL10', lambda r: r['priceCode'] < 100),
    ('Control rackets', lambda r: r['style'] == 'Control'),
    ('2026 rackets', lambda r: r['year'] == '2026'),
    ('Best sellers', lambda r: (r['rank'] if r['rank'] is not None else 9999) < 120),
]


def used(): return json.load(open(USED, encoding='utf-8')).get('usados', {}) if os.path.exists(USED) else {}


def choose(rackets, game, day, rnd, site, work, ids=None, theme=None):
    n = 3 if game == 'price' else 8; u = used(); by = {r['id']: r for r in rackets}
    if ids: out = [by[i] for i in ids]; pool = []
    else:
        out = []
        ok = [r for r in rackets if r['available'] and not BAD.search(r['name']) and r['price'] and r.get('imgLocal')]
        rank = lambda r: r['rank'] if r['rank'] is not None else 9999
        old = lambda r: 0 if (day.toordinal() - u.get(str(r['id']), 0)) > (6 if n == 8 else 10) else 1
        k = day.toordinal() * 3 + ('price', 'arena', 'race').index(game)
        # só temas com raquetes suficientes, para o título ser sempre verdade
        good = [x for x in (THEMES[(k + i) % len(THEMES)] for i in range(len(THEMES))) if sum(map(x[1], ok)) >= n * 2]
        t = good[0]; theme = t[0]
        pool = sorted([r for r in ok if t[1](r)], key=lambda r: (old(r), rank(r) + rnd.uniform(0, 90)))
    sel, brands = [], {}
    def take(r):
        try: cutout.cut(os.path.join(site, r['imgLocal'].lstrip('/')), os.path.join(work, f'k{len(sel)}.png'))
        except Exception as e: print('foto recusada:', r['name'], e); return False
        sel.append(r); brands[r['brand']] = brands.get(r['brand'], 0) + 1; return True
    for r in out:
        if not take(r): raise SystemExit('recorte falhou')
    for lim in (1, 2, 3, 8):
        for r in pool:
            if len(sel) < n and r not in sel and brands.get(r['brand'], 0) < lim and names.clean(r)['name'] not in [names.clean(x)['name'] for x in sel]: take(r)
        if n == 3 and len(sel) >= 3: break
    assert len(sel) == n, 'raquetes a menos'
    return theme or 'Pick your racket', sel
