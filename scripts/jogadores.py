"""Páginas "a raquete de <jogador>" (ex.: /arturo-coello-padel-racket/) e o índice /pro-padel-rackets/.

A linha de cada jogador vem dos nomes dos produtos na loja (as raquetes assinadas trazem o nome do jogador
ou o nome da linha dele). Não afirmamos que o jogador usa exatamente aquele modelo em competição: dizemos qual
é a linha com o nome dele, qual é a versão topo e qual a mais acessível. Refeito todas as manhãs.
"""
import datetime, html, os, re, shutil
import produtos as pr
import guias as gu

E = html.escape
MIN = 2
# nome, slug, linha (como a marca lhe chama), regex sobre o nome do produto
PLAYERS = [
    ('Agustín Tapia', 'agustin-tapia', 'NOX AT10', r'\bAT10\b|Tapia'),
    ('Arturo Coello', 'arturo-coello', 'Head Coello', r'Coello'),
    ('Ale Galán', 'ale-galan', 'adidas Metalbone', r'Metalbone|Gal[aá]n'),
    ('Juan Lebrón', 'juan-lebron', 'Babolat Viper', r'Viper|Lebr[oó]n'),
    ('Franco Stupaczuk', 'franco-stupaczuk', 'Siux Electra', r'Electra|Stupaczuk'),
    ('Leo Augsburger', 'leo-augsburger', 'Siux Fenix', r'Fenix|Augsburger'),
    ('Paquito Navarro', 'paquito-navarro', 'Bullpadel Hack', r'\bHack\b|Paquito'),
    ('Miguel Lamperti', 'miguel-lamperti', 'NOX ML10', r'\bML10\b|Lamperti'),
    ('Alex Chozas', 'alex-chozas', 'Siux Pegasus', r'Pegasus|Chozas'),
    ('Edu Alonso', 'edu-alonso', 'NOX EA10', r'\bEA10\b|Edu Alonso'),
    ('Mike Yanguas', 'mike-yanguas', 'LOK Maxx Hype', r'Yanguas'),
    ('Tino Libaak', 'tino-libaak', 'Siux Diablo', r'Libaak'),
    ('Sanyo Gutiérrez', 'sanyo-gutierrez', 'StarVie', r'Sanyo'),
    ('Bea González', 'bea-gonzalez', 'Bullpadel Pearl', r'Bea Gonz'),
    ('Ari Sánchez', 'ari-sanchez', 'adidas Arrow Hit', r'Ari S[aá]nchez|A\. S[aá]nchez'),
    ('Delfi Brea', 'delfi-brea', 'Bullpadel Vertex 05 W', r'Delfi|Brea\b'),
    ('Marta Ortega', 'marta-ortega', 'adidas Cross It Light', r'Ortega'),
    ('Sofía Araújo', 'sofia-araujo', 'Siux Valkiria', r'Ara[uú]jo|Valkiria'),
    ('Aranzazu Osoro', 'aranzazu-osoro', 'NOX VK10', r'Osoro|\bVK10\b'),
]


def year(r):
    m = re.findall(r'20\d\d', r['name'])
    return int(m[-1]) if m else 0


def pro_model(L):
    """A versão topo: a mais recente, com 'Pro' ou o nome do jogador, e de nível avançado; desempata pelo preço."""
    def key(r):
        n = r['name']
        return (year(r), r.get('level') == 'Advanced', bool(re.search(r'\bPro\b|Genius|Ale Gal|by ', n)), not re.search(r'\b(Team|Light|Junior|Jr|Motion|Lite|Ctrl|Control|W)\b', n), r['rrp'])
    return max(L, key=key)


def easy_model(L, top):
    easier = [r for r in L if r is not top and r.get('level') in ('Intermediate', 'Beginner')]
    if not easier:
        easier = [r for r in L if r is not top and (r.get('feel') == 'Soft' or re.search(r'\b(Team|Light|Motion|Lite)\b', r['name']))]
    return min(easier, key=lambda r: (r.get('level') != 'Intermediate', r['priceCode'])) if easier else None


def page(name, slug, line, L, others):
    first = name.split()[0]
    last = name.split()[-1]
    top = pro_model(L)
    easy = easy_model(L, top)
    yr = gu.season()
    lo, hi = min(r['priceCode'] for r in L), max(r['priceCode'] for r in L)
    lede = (f'{name}\'s signature rackets belong to the <b>{E(line)}</b> range. The top version in stock today is the '
            f'<a href="/{pr.path_of(top)}">{E(top["name"])}</a>, at {pr.eur(top["priceCode"])} with our code.')
    if easy:
        lede += (f' If you are not at an advanced level, the <a href="/{pr.path_of(easy)}">{E(easy["name"])}</a> '
                 f'({pr.eur(easy["priceCode"])}) gives you the same look with a more forgiving, easier feel.')
    sh = top.get('shape'); bal = top.get('balance')
    spec = ', '.join(x for x in [sh and sh.lower() + ' shape', bal and bal.lower() + ' balance', gu.wt(top), top.get('feel') and top['feel'].lower() + ' feel'] if x)
    picks = sorted(L, key=lambda r: (r is not top, r is not easy, -year(r), r.get('rank') or 999))[:10]
    body = (f'<p class="lede">{lede}</p>'
            f'<div class="prose"><p>The {E(top["name"])} has a {E(spec)}. {len(L)} rackets from the {E(line)} range are in stock at PadelPROShop, from {pr.eur(lo)} to {pr.eur(hi)} with code {pr.CODE}. '
            f'Professional players often compete with customised versions of their signature model, so the retail racket can differ slightly in weight or balance.</p></div>'
            f'{gu.COUPON}<h2>{E(name)}\'s rackets in stock</h2>'
            + ''.join(gu.item(i + 1, r, 'Pro version' if r is top else ('Easier version' if r is easy else ''), ('Power', 'Control', 'Comfort')) for i, r in enumerate(picks)))
    body += ('<section><h2>Other pro players\' rackets</h2><div class="gl">' + ''.join(f'<a href="/{s}-padel-racket/"><b>{E(n)}</b><span>{E(l)}</span></a>' for n, s, l in others if s != slug) + '</div></section>')
    qa = [(f'What padel racket does {name} use?', f'{name}\'s signature range is the {line}. The top version in stock is the {top["name"]}; pros sometimes play with customised versions of it.'),
          (f'Is {first} {last}\'s racket good for intermediate players?', (f'The pro version is demanding. The {easy["name"]} is the easier option in the same range for intermediate players.' if easy else f'The {line} rackets are mostly built for advanced players; intermediate players may prefer a softer, more forgiving model.')),
          (f'How much is {name}\'s racket?', f'Today the {line} rackets in stock cost from {pr.eur(lo)} to {pr.eur(hi)} with code {pr.CODE}, which takes an extra 10% off at PadelPROShop.')]
    title = f"{name}'s Padel Racket ({yr}): Which Racket Does {last} Use?"
    desc = f"Which racket does {name} use? The {line} range: the pro version, the easier version and all {len(L)} models in stock with prices including 10% code {pr.CODE}."
    return title, desc, body + gu.faq_html(qa), [gu.list_ld(f"{name}'s padel rackets", picks), gu.faq_ld(qa)]


def build(cat):
    R = [r for r in cat['rackets'] if r['available'] and not gu.JR.search(r['name'])]
    found = []
    for name, slug, line, rx in PLAYERS:
        L = [r for r in R if re.search(rx, r['name'], re.I)]
        if len(L) >= MIN:
            found.append((name, slug, line, L))
    others = [(n, s, l) for n, s, l, _ in found]
    gu.PLAYERS = [(n, f'{s}-padel-racket/') for n, s, _, _ in found]
    paths = []
    for name, slug, line, L in found:
        title, desc, body, ld = page(name, slug, line, L, others)
        path = f'{slug}-padel-racket/'
        out = os.path.join(pr.BASE, 'site', path)
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(
            gu.shell(path, title, desc, f"{name}'s padel racket", body, ld, [('padelcoupon', '/'), ('Pro players', '/pro-padel-rackets/')]))
        paths.append(path)
    # índice
    yr = gu.season()
    body = ('<p class="lede">The signature rackets of the best padel players in the world, with the pro version, the easier version and every model in stock at PadelPROShop. '
            'Prices include our 10% code and are updated every morning.</p>' + gu.COUPON +
            '<div class="gl">' + ''.join(f'<a href="/{s}-padel-racket/"><b>{E(n)}</b><span>{E(l)} · {len(L)} in stock · from {pr.eur(min(r["priceCode"] for r in L))}</span></a>' for n, s, l, L in found) + '</div>')
    qa = [('Which padel racket do the pros use?', 'Most top players have a signature range with their name: for example Agustín Tapia with the NOX AT10, Arturo Coello with the Head Coello and Ale Galán with the adidas Metalbone. Each page above lists the rackets of that range in stock.'),
          ('Should I buy the same racket as my favourite player?', 'Only if your level allows it: pro versions are stiff and demanding. Most ranges include an easier version, marked on each page.')]
    out = os.path.join(pr.BASE, 'site', 'pro-padel-rackets')
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(gu.shell('pro-padel-rackets/', f'Pro Padel Players\' Rackets ({yr}): What Do the Pros Play With?',
        'The rackets of Tapia, Coello, Galán, Lebrón, Stupaczuk and more: pro versions, easier versions and prices with 10% code PADELPT.', 'Pro padel players\' rackets', body + gu.faq_html(qa), [gu.faq_ld(qa)],
        [('padelcoupon', '/'), ('Guides', '/guides/')]))
    paths.append('pro-padel-rackets/')
    print('jogadores:', len(found), 'páginas')
    return paths
