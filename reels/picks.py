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


NIVEIS = ['Beginner', 'Intermediate', 'Advanced']
FICHAS = {x['id']: x for x in json.load(open(os.path.join(HERE, 'fichas.json'), encoding='utf-8'))['raquetes']}


def niveis(r):
    """Níveis a que a raquete serve: ficha confirmada à mão ou, sem ela, o nível da loja alargado pela forma e dureza."""
    if r['id'] in FICHAS: return FICHAS[r['id']]['niveis']
    v, facil = r['level'], r['shape'] != 'Diamond' and r['feel'] != 'Hard'
    if v == 'Advanced' and facil: return ['Intermediate', 'Advanced']
    if v == 'Intermediate' and r['shape'] == 'Round' and r['feel'] == 'Soft': return ['Beginner', 'Intermediate']
    if v == 'Intermediate' and r['shape'] == 'Diamond': return ['Intermediate', 'Advanced']
    return [v]


def used(): return json.load(open(USED, encoding='utf-8')).get('usados', {}) if os.path.exists(USED) else {}


GIVEAWAY = re.compile(r'attack|power|pwr|ctrl|control|round|diamond|team|light', re.I)  # o nome dava a resposta
LOW = lambda r: r['level'] in ('Beginner', 'Intermediate')


def choose(rackets, game, day, hora, rnd, site, work, ids=None, theme=None):
    n = 1 if game == 'quiz' else 8; u = used(); by = {r['id']: r for r in rackets}
    if ids: out = [by[i] for i in ids]; pool = []
    else:
        out = []
        ok = [r for r in rackets if r['available'] and not BAD.search(r['name']) and r['price'] and r.get('imgLocal')]
        if game == 'quiz':  # só raquetes com nível e forma publicados pela loja; alterna níveis para a resposta variar
            ok = [r for r in ok if r['shape'] in ('Round', 'Teardrop', 'Diamond') and r['level'] in ('Beginner', 'Intermediate', 'Advanced') and not {'shape', 'level'} & set(r.get('src') or {}) and not GIVEAWAY.search(r['name'])]
            novas = [i for i in FICHAS if day.toordinal() - u.get(str(i), 0) > 45]
            conf = sorted((r for r in ok if r['id'] in novas), key=lambda r: novas.index(r['id']))
            if conf: ok = conf[:1]
            else: ok = [r for r in ok if LOW(r) == (day.toordinal() % 2 == 0)] or ok
        rank = lambda r: r['rank'] if r['rank'] is not None else 9999
        old = lambda r: 0 if (day.toordinal() - u.get(str(r['id']), 0)) > (6 if n == 8 else 45) else 1
        k = day.toordinal() * 3 + (hora - 2) // 6
        # só temas com raquetes suficientes, para o título ser sempre verdade
        good = [('Racket of the day', lambda r: True)] if game == 'quiz' else [x for x in (THEMES[(k + i) % len(THEMES)] for i in range(len(THEMES))) if sum(map(x[1], ok)) >= n * 2]
        t = good[0]; theme = t[0]
        pool = sorted([r for r in ok if t[1](r)], key=lambda r: (old(r), rank(r) + rnd.uniform(0, 90)))
    sel, brands = [], {}
    def take(r):
        try: cutout.cut(os.path.join(site, r['imgLocal'].lstrip('/')), os.path.join(work, f'k{len(sel)}.png'), r.get('img'))
        except Exception as e: print('foto recusada:', r['name'], e); return False
        sel.append(r); brands[r['brand']] = brands.get(r['brand'], 0) + 1; return True
    for r in out:
        if not take(r): raise SystemExit('recorte falhou')
    for lim in (1, 2, 3, 8):
        for r in pool:
            if len(sel) < n and r not in sel and brands.get(r['brand'], 0) < lim and names.clean(r)['name'] not in [names.clean(x)['name'] for x in sel]: take(r)
    assert len(sel) == n, 'raquetes a menos'
    return theme or 'Pick your racket', sel
