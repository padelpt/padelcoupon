"""Guias de compra para o Google ("best padel rackets 2027", "how to choose a padel racket", ...).

  site/guides/                                   índice dos guias
  site/best-padel-rackets/                       guia principal (vencedores por categoria)
  site/best-padel-rackets-for-women/  ...        guias temáticos
  site/how-to-choose-a-padel-racket/             guia de escolha (texto fixo + exemplos do catálogo)

As escolhas são refeitas todos os dias a partir do catálogo: juntam o que mais vende na loja com as
pontuações calculadas a partir das especificações. Nada de "testámos": o texto diz como escolhemos.
Chamado por paginas.py: build(cat) devolve a lista de caminhos.
"""
import datetime, html, json, math, os, re, shutil
import produtos as pr

E = html.escape
URL = pr.URL
CODE = pr.CODE
AX = {n: i for i, (n, _) in enumerate(pr.AXES)}
JR = re.compile(r'\b(junior|jr|kids?|boy|girl|niñ[oa])\b', re.I)
KEY = ('shape', 'balance', 'feel', 'weight')


def season():
    t = datetime.date.today()
    return t.year + 1 if t.month >= 11 else t.year


def fam(y):
    """Família do modelo (para não repetir cores/edições do mesmo modelo)."""
    n = re.sub(r'\(.*?\)', '', y['name'].lower())
    n = re.sub(r'\b(20\d\d|w|woman|women|lady|light|black|white|blue|red|pink|green|purple|gold|silver|glow|edt|exclusive)\b', ' ', n)
    return ' '.join(n.split()[:3])


def popularity(r):
    """0–10: 10 para os mais vendidos, cai devagar."""
    k = r.get('rank')
    if k is None: return 3
    return max(0, 10 - math.log(k / 5 + 1) * 2.2)


def estimated(r):
    return sum(1 for k in KEY if (r['src'].get(k) or '').startswith('deduced'))


def sc(r, axis):
    v = pr.scores(r)[AX[axis]]
    return v if v is not None else 5


def pick(pool, score, n, seen=None):
    seen = set() if seen is None else seen
    out = []
    for r in sorted(pool, key=lambda r: -(score(r) + popularity(r) * .45 - estimated(r) * .35)):
        if fam(r) in seen: continue
        seen.add(fam(r)); out.append(r)
        if len(out) == n: break
    return out


def wt(r):
    return pr.wt(r)


def off(r):
    return round((1 - r['priceCode'] / r['rrp']) * 100) if r['rrp'] > r['priceCode'] else 0


# ---------------------------------------------------------------- textos de cada escolha
AVG = {}


def why(r, focus=()):
    s = pr.scores(r)
    a = AVG.get(r.get('level'), AVG.get(None))
    names = [n for n, _ in pr.AXES]
    strong = sorted([(s[i] - a[i], names[i]) for i in range(len(names)) if s[i] is not None and s[i] - a[i] >= .6], reverse=True)
    weak = sorted([(a[i] - s[i], names[i]) for i in range(len(names)) if s[i] is not None and a[i] - s[i] >= .8], reverse=True)
    parts = []
    shape = r.get('shape')
    shape_txt = {'Round': 'a round head that keeps the sweet spot low and wide', 'Teardrop': 'a teardrop head that balances power and control',
                 'Diamond': 'a diamond head that puts the weight up top for smashes', 'Geometric': 'a geometric head that leans towards attack'}.get(shape)
    bits = [b for b in [shape_txt, r.get('balance') and f"{r['balance'].lower()} balance", wt(r) and wt(r).replace('–', ' to '),
                        r.get('feel') and f"a {r['feel'].lower()} feel"] if b]
    if bits:
        parts.append(f"It has {', '.join(bits[:-1]) + ' and ' + bits[-1] if len(bits) > 1 else bits[0]}.")
    lvl = (r.get('level') or 'all').lower()
    focus_good = [n for n in focus if s[AX[n]] is not None and s[AX[n]] - a[AX[n]] >= .3]
    top = [n for _, n in strong if n != 'Value'][:2]
    lead = focus_good[:1] + [n for n in top if n not in focus_good][:1]
    if lead:
        parts.append(f"In our spec-based scores it beats the average {lvl} racket on {' and '.join(x.lower() for x in lead)}.")
    k = r.get('rank')
    if k is not None and k <= 25:
        parts.append('It is also one of the best sellers at PadelPROShop right now.')
    elif k is not None and k <= 80:
        parts.append('It sells well at PadelPROShop, which usually means few surprises.')
    if off(r) >= 20:
        parts.append(f"Today it is {off(r)}% below the shop's RRP with our code.")
    keep = ''
    w = [n for _, n in weak if n != 'Value']
    if w:
        keep = f"Less suited if you want {w[0].lower()}" + {'Power': ': it is not the racket to finish points with smashes.', 'Control': ': mistakes are less forgiving off-centre.',
                                                           'Comfort': ': the stiffer build passes more vibration to the arm.', 'Handling': ': it feels heavier in fast exchanges at the net.',
                                                           'Spin': ': the smooth face grips the ball less.'}[w[0]]
    elif s[AX['Value']] is not None and s[AX['Value']] < 3:
        keep = 'It is a premium price; the cheaper picks in this guide get you most of the way.'
    if estimated(r):
        keep = (keep + ' ' if keep else '') + 'Some specs are not published by the brand yet, so a few values are estimated.'
    return ' '.join(parts), keep


def chips(r):
    if r.get('cat'):
        return [x for x in [r.get('sub'), r.get('sizes') and f"Sizes {r['sizes'][0]}–{r['sizes'][-1]}" if r.get('sizes') else None] if x]
    return [x for x in [r.get('level'), r.get('shape'), r.get('balance') and r['balance'] + ' balance', wt(r), r.get('feel') and r['feel'] + ' feel'] if x]


def bars(r, axes):
    out = ''
    for n in axes:
        v = pr.scores(r)[AX[n]]
        if v is None: continue
        out += f'<div class="mb"><span>{n}</span><i><b style="width:{v * 10:.0f}%"></b></i><em>{v:.1f}</em></div>'
    return f'<div class="mbs">{out}</div>' if out else ''


def item(i, r, label='', axes=('Power', 'Control', 'Comfort'), text=None):
    img = r.get('imgLocal') or r.get('img') or ''
    if text is None:
        text = why(r, axes) if not r.get('cat') else (other_why(r), '')
    w, keep = text
    was = f'<s>{pr.eur(r["rrp"])}</s>' if r['rrp'] > r['priceCode'] else ''
    return f'''<article class="pk" id="pick-{i}">
<a class="pim" href="/{pr.path_of(r)}">{f'<span class="off">−{off(r)}%</span>' if off(r) else ''}<img src="{E(img)}" alt="{E(r['name'])}" loading="lazy"></a>
<div class="pbd">
<div class="ph"><span class="n">{i}</span>{f'<span class="lb">{E(label)}</span>' if label else ''}</div>
<h3><a href="/{pr.path_of(r)}">{E(r['name'])}</a></h3>
<div class="pp"><b>{pr.eur(r['priceCode'])}</b>{was}<span>with code {CODE}</span></div>
<div class="chips">{''.join(f'<span>{E(c)}</span>' for c in chips(r))}</div>
{bars(r, axes) if not r.get('cat') else ''}
<p>{E(w)}</p>{f'<p class="kp"><b>Keep in mind:</b> {E(keep)}</p>' if keep else ''}
<div class="pa"><a class="btn" href="{E(r['buy'])}" target="_blank" rel="noopener">View at PadelPROShop</a><a class="bt2" href="/{pr.path_of(r)}">Specs &amp; price history</a></div>
</div></article>'''


def other_why(x):
    parts = []
    k = x.get('rank')
    if k is not None and k <= 60: parts.append('One of the best sellers in its category at PadelPROShop.')
    if off(x) >= 15: parts.append(f'{off(x)}% below the shop RRP today with our code.')
    if x.get('sizes') and x.get('cat') == 'shoes': parts.append(f"{len(x['sizes'])} sizes in stock right now ({', '.join(x['sizes'][:6])}{'…' if len(x['sizes']) > 6 else ''}).")
    if x.get('year'): parts.append(f"From the {x['year']} collection.")
    return ' '.join(parts) or 'A popular choice at PadelPROShop.'


# ---------------------------------------------------------------- página
CSS = pr.CSS + '''
.upd{font-size:13px;color:#5b6b7c;margin:-8px 0 16px}.lede{font-size:17px;max-width:760px;margin:0 0 16px}
.prose{max-width:780px}.prose p,.prose li{color:#2b3a4a}.prose h2{margin-top:30px;font-size:22px}.prose h3{font-size:17px;margin:20px 0 6px}
.qp{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:0;padding:0;list-style:none}
.qp a{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid #dde3ea;border-radius:14px;padding:10px;text-decoration:none}.qp a:hover{border-color:#0f1b2d}
.qp img{width:56px;height:56px;object-fit:contain;flex:none}.qp small{display:block;font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#2e7d5b}.qp strong{display:block;font-size:14px;line-height:1.3}.qp em{font-style:normal;font-weight:800;font-size:14px}
.pk{display:grid;grid-template-columns:260px minmax(0,1fr);gap:20px;background:#fff;border:1px solid #dde3ea;border-radius:18px;padding:18px;margin:14px 0}
.pim{position:relative;display:grid;place-items:center;background:#fff;border-radius:12px;aspect-ratio:1}.pim img{width:90%;height:90%;object-fit:contain}
.ph{display:flex;align-items:center;gap:8px}.ph .n{width:30px;height:30px;border-radius:50%;background:#0f1b2d;color:#d4f24a;display:grid;place-items:center;font-weight:800;font-size:14px}
.ph .lb{background:#d4f24a;color:#0f1b2d;font-weight:700;font-size:13px;border-radius:999px;padding:3px 11px}
.pk h3{font-size:20px;line-height:1.25;margin:8px 0 4px;letter-spacing:-.01em}.pk h3 a{text-decoration:none}.pk h3 a:hover{text-decoration:underline}
.pp{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.pp b{font-size:24px}.pp s{color:#5b6b7c;font-size:14px}.pp span{color:#2e7d5b;font-weight:700;font-size:13px}
.chips{display:flex;flex-wrap:wrap;gap:5px;margin:10px 0}.chips span{background:#eef2f7;border-radius:999px;font-size:12.5px;font-weight:600;padding:3px 10px}
.mbs{display:grid;gap:5px;max-width:420px;margin:4px 0 10px}.mb{display:grid;grid-template-columns:78px minmax(0,1fr) 30px;gap:8px;align-items:center;font-size:13px}
.mb i{height:8px;background:#eef2f7;border-radius:4px;overflow:hidden}.mb i b{display:block;height:100%;background:#0f1b2d;border-radius:4px}.mb em{font-style:normal;font-weight:700;text-align:right}
.pk p{margin:6px 0;font-size:15px}.pk .kp{color:#5b6b7c;font-size:14px}
.pa{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}.pa .btn{width:auto;flex:1 1 200px;min-height:46px;font-size:15px}
.bt2{display:flex;align-items:center;justify-content:center;flex:1 1 180px;min-height:46px;border:1.5px solid #0f1b2d;border-radius:12px;font-weight:700;font-size:15px;text-decoration:none}
.cpbox{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;background:#0f1b2d;color:#fff;border-radius:16px;padding:14px 18px;margin:18px 0}
.cpbox b{color:#d4f24a;font-size:22px;letter-spacing:.08em}.cpbox span{color:#c9d3e2;font-size:14px}.cpbox button{background:#d4f24a;color:#0f1b2d;border:0;border-radius:10px;font:700 14px Sora,system-ui,sans-serif;min-height:42px;padding:0 16px;cursor:pointer}
.how{background:#f4f8e2;border-radius:14px;padding:14px 18px;font-size:14px;margin:18px 0}.how p{margin:4px 0}
.gl{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}.gl a{background:#fff;border:1px solid #dde3ea;border-radius:14px;padding:14px 16px;text-decoration:none;display:block}.gl a:hover{border-color:#0f1b2d}
.gl b{display:block;font-size:15px}.gl span{font-size:13px;color:#5b6b7c}
table.t{border-collapse:collapse;width:100%;font-size:14px;background:#fff;border-radius:12px;overflow:hidden}table.t th,table.t td{text-align:left;padding:9px 12px;border-bottom:1px solid #eef1f5;vertical-align:top}table.t th{background:#0f1b2d;color:#fff;font-size:13px}
@media(max-width:760px){.pk{grid-template-columns:minmax(0,1fr);padding:14px}.pim{aspect-ratio:auto;height:220px}.pk h3{font-size:18px}.qp{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.qp a{flex-direction:column;align-items:flex-start;gap:4px;padding:9px}.qp img{width:44px;height:44px}.qp strong{font-size:13px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.qp small{font-size:10px}.nav a{padding:6px 7px;font-size:13px}.tw{overflow-x:auto}}
'''


CSS_EXTRA = ''


def fit(title, desc):
    t = title.replace(' | padelcoupon', '')
    title = t + ' | padelcoupon' if len(t) <= 48 else t
    if len(desc) > 158: desc = desc[:157].rsplit(' ', 1)[0].rstrip(',;:') + '…'
    return title, desc


def shell(path, title, desc, h1, body, ld, crumbs):
    title, desc = fit(title, desc)
    bc = ' › '.join(f'<a href="{h}">{E(n)}</a>' for n, h in crumbs) + f' › {E(h1)}'
    ld = ld + [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': URL + h} for i, (n, h) in enumerate(crumbs + [(h1, '/' + path)])]}]
    today = datetime.date.today()
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{URL}/{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{URL}/{path}"><meta property="og:type" content="article"><meta property="og:image" content="{URL}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Ccircle cx=%2216%22 cy=%2216%22 r=%2214%22 fill=%22%23d4f24a%22/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}{CSS_EXTRA}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="strip" href="https://padelproshop.com/discount/PADEL10?redirect=/en" target="_blank" rel="noopener sponsored"><b>Use code {CODE} · 10% OFF</b> everything at PadelPROShop →</a>
<header class="top"><div class="tin"><a class="logo" href="/">padel<span>coupon</span></a><nav class="nav" aria-label="Main"><a href="/">Rackets</a><a href="/padel-shoes/">Shoes</a><a href="/padel-bags/">Bags</a><a href="/guides/">Guides</a><a href="/padelproshop-discount-code/">Discount code</a></nav></div></header>
<main>
<nav class="bc" aria-label="Breadcrumb">{bc}</nav>
<h1>{E(h1)}</h1>
<p class="upd">Updated {today.strftime('%-d %B %Y')} · picks, prices and stock refreshed every morning</p>
{body}
</main>
<footer>padelcoupon is an independent comparison site, not operated by PadelPROShop. We have not play-tested every racket: picks combine what sells most at PadelPROShop with scores worked out from each racket's specs. Prices and stock come from padelproshop.com and are refreshed every morning; the shop's checkout price is the final one. Code {CODE} is our official partner code.</footer>
<script>document.querySelectorAll('[data-cp]').forEach(b=>b.addEventListener('click',async e=>{{try{{await navigator.clipboard.writeText('{CODE}');b.textContent='Copied!'}}catch(x){{b.textContent='{CODE}'}}}}));</script>
</body>
</html>
'''


COUPON = f'<div class="cpbox"><div><b>{CODE}</b><br><span>Extra 10% off everything at PadelPROShop, sale items included. Prices below already include it.</span></div><button type="button" data-cp>Copy code</button></div>'


def faq_html(qa):
    return '<section><h2>FAQ</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qa) + '</section>'


def faq_ld(qa):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}


def list_ld(name, picks):
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'name': name, 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': f'{URL}/{pr.path_of(r)}', 'name': r['name']} for i, r in enumerate(picks)]}


def quick(rows):
    out = ''
    for lab, r in rows:
        img = r.get('imgLocal') or r.get('img') or ''
        out += (f'<li><a href="#pick-{rows.index((lab, r)) + 1}"><img src="{E(img)}" alt="" loading="lazy"><span><small>{E(lab)}</small>'
                f'<strong>{E(r["name"])}</strong><em>{pr.eur(r["priceCode"])}</em></span></a></li>')
    return f'<ul class="qp">{out}</ul>'


HOW = ('<div class="how"><b>How we pick</b><p>We start from every racket in stock at PadelPROShop today and rank them by how well they fit the goal of this guide, '
       'using scores from 1 to 10 that we work out from each racket\'s shape, balance, weight, feel and materials. We then favour models that sell well '
       'and whose specs are confirmed by the brand, and keep only one colour or edition per model. The list is rebuilt every morning, so out-of-stock '
       'rackets drop out and price changes show up the next day.</p></div>')


# ---------------------------------------------------------------- guias de raquetes
def racket_guides(R):
    A = [r for r in R if r['available'] and not JR.search(r['name'])]
    s = lambda ax: (lambda r: sc(r, ax))
    women = re.compile(r'\b(w|wom[ae]n|lady|femme)\b', re.I)
    G = []

    # 1) guia principal: vencedores por categoria
    seen = set()
    cats = [
        ('Best overall', lambda r: (sc(r, 'Power') + sc(r, 'Control') + sc(r, 'Comfort')) / 3 + popularity(r) * .5, ('Power', 'Control', 'Comfort'), A),
        ('Best value', lambda r: sc(r, 'Value') * .6 + (sc(r, 'Control') + sc(r, 'Comfort')) / 5, ('Value', 'Control', 'Comfort'), [r for r in A if r['priceCode'] <= 140]),
        ('Best for control', s('Control'), ('Control', 'Comfort', 'Handling'), A),
        ('Best for power', s('Power'), ('Power', 'Spin', 'Control'), A),
        ('Best for beginners', lambda r: sc(r, 'Comfort') + sc(r, 'Control') * .7 + sc(r, 'Value') * .4, ('Comfort', 'Control', 'Value'), [r for r in A if r['level'] == 'Beginner']),
        ('Best for intermediate players', lambda r: (sc(r, 'Control') + sc(r, 'Power')) / 2 + sc(r, 'Comfort') * .3, ('Power', 'Control', 'Comfort'), [r for r in A if r['level'] == 'Intermediate']),
        ('Best for advanced players', lambda r: (sc(r, 'Power') + sc(r, 'Control')) / 2 + sc(r, 'Spin') * .2, ('Power', 'Control', 'Spin'), [r for r in A if r['level'] == 'Advanced']),
        ('Most comfortable', s('Comfort'), ('Comfort', 'Control', 'Handling'), A),
        ('Best lightweight', s('Handling'), ('Handling', 'Comfort', 'Control'), [r for r in A if (r['weightMin'] or 999) <= 355]),
        ('Best for spin', lambda r: sc(r, 'Spin') + sc(r, 'Power') * .3, ('Spin', 'Power', 'Control'), A),
    ]
    rows = []
    for lab, f, axes, pool in cats:
        p = pick(pool, f, 1, seen)
        if p: rows.append((lab, p[0], axes))
    yr = season()
    picks = [r for _, r, _ in rows]
    body = (f'<p class="lede">The padel rackets we would point most players to right now, one winner per category: best overall, best value, control, power, '
            f'by level, comfort, weight and spin. Every pick is in stock at PadelPROShop today and the price shown already includes our 10% code.</p>'
            f'<h2>Quick picks</h2>{quick([(l, r) for l, r, _ in rows])}{COUPON}'
            + ''.join(item(i + 1, r, l, ax) for i, (l, r, ax) in enumerate(rows)) + HOW +
            '<section><h2>More padel racket guides</h2><div class="gl">' + ''.join(
                f'<a href="/{p}"><b>{E(t)}</b><span>{E(d)}</span></a>' for p, t, d in GUIDE_LINKS if p != 'best-padel-rackets/') + '</div></section>')
    qa = [(f'What is the best padel racket in {yr}?', f'There is no single best racket for everyone. Our best overall pick today is the {rows[0][1]["name"]}, '
                                                      f'but control players, beginners and hard hitters are better served by the category winners on this page.'),
          ('Which padel racket shape should I choose?', 'Round rackets are the most forgiving and suit control and beginners; teardrop rackets balance power and control; '
                                                       'diamond rackets put the weight in the head for powerful smashes but are less forgiving.'),
          ('How much should I spend on a padel racket?', 'Beginners rarely need more than €100–150. Intermediate players get the most for their money between €150 and €250, '
                                                         'and top-end carbon rackets cost €250–400. Code PADEL10 takes another 10% off any of them at PadelPROShop.'),
          ('How often is this list updated?', 'Every morning, with the latest stock and prices from PadelPROShop.')]
    G.append(dict(path='best-padel-rackets/', title=f'Best Padel Rackets {yr}: Top Picks by Category + 10% Code | padelcoupon',
                  desc=f'The best padel rackets for {yr}: best overall, best value, control, power, beginners, comfort and lightweight picks, with specs, scores and prices including 10% code PADEL10.',
                  h1=f'Best padel rackets {yr}', body=body + faq_html(qa), ld=[list_ld(f'Best padel rackets {yr}', picks), faq_ld(qa)]))

    # 2) guias temáticos com lista ordenada
    def themed(path, h1, title, desc, lede, pool, f, axes, qa, intro_extra='', n=8):
        p = pick(pool, f, n)
        if len(p) < 3: return None
        body = (f'<p class="lede">{lede}</p>{intro_extra}<h2>Quick picks</h2>{quick([(f"#{i + 1}", r) for i, r in enumerate(p[:4])])}{COUPON}'
                + ''.join(item(i + 1, r, 'Top pick' if i == 0 else '', axes) for i, r in enumerate(p)) + HOW)
        G.append(dict(path=path, title=title, desc=desc, h1=h1, body=body + faq_html(qa), ld=[list_ld(h1, p), faq_ld(qa)]))

    wpool = [r for r in A if women.search(r['name'])] + [r for r in A if not women.search(r['name']) and (r['weightMax'] or 999) <= 355]
    themed('best-padel-rackets-for-women/', f'Best padel rackets for women {yr}',
           f'Best Padel Rackets for Women {yr}: Women\'s Editions & Light Rackets | padelcoupon',
           f'The best padel rackets for women in {yr}: women\'s editions and light rackets from Bullpadel, Oxdog, Drop Shot and more, with today\'s prices including 10% code PADEL10.',
           'Women\'s editions are usually the same racket in a lighter build (around 340–355 g) with a slightly lower balance, which makes them quicker and easier on the arm. '
           'Below are the best women\'s models in stock plus other light rackets that suit the same needs.',
           wpool, lambda r: sc(r, 'Handling') * .6 + sc(r, 'Comfort') * .5 + (sc(r, 'Control') + sc(r, 'Power')) / 4 + (1.5 if women.search(r['name']) else 0),
           ('Handling', 'Comfort', 'Control'),
           [('Do women need a different padel racket?', 'Not necessarily. Women\'s editions are lighter and often have a softer, lower balance, but the right racket depends on your level and style, not your gender. Many women play with standard models and many men use lighter rackets.'),
            ('What weight should a women\'s padel racket be?', 'Most women\'s rackets weigh 340–360 g. Lighter rackets are quicker at the net and kinder to the arm; heavier ones give more power on smashes.'),
            ('Does code PADEL10 work on women\'s rackets?', 'Yes, it takes 10% off everything at PadelPROShop, sale items included.')])

    cpool = [r for r in A if r.get('feel') in ('Soft', 'Medium') and (r['weightMin'] or 999) <= 365 and r.get('shape') in ('Round', 'Teardrop')]
    themed('best-padel-rackets-for-tennis-elbow/', f'Best padel rackets for tennis elbow {yr}',
           f'Best Padel Rackets for Tennis Elbow {yr}: Soft, Light & Comfortable | padelcoupon',
           f'Padel rackets that are kinder to your arm: soft feel, low or medium balance and moderate weight. Our {yr} picks with today\'s prices and 10% code PADEL10.',
           'If your elbow or forearm complains after playing, a softer and lighter racket with the weight closer to the handle can help reduce the strain. '
           'These picks combine a soft or medium feel, a round or teardrop shape and a moderate weight.',
           cpool, lambda r: sc(r, 'Comfort') * 1.2 + sc(r, 'Handling') * .5 + sc(r, 'Control') * .3 - (1 if r.get('balance') == 'High' else 0),
           ('Comfort', 'Handling', 'Control'),
           [('What makes a padel racket good for tennis elbow?', 'A soft core (soft EVA or foam), fibreglass or hybrid faces that absorb vibration, a low or medium balance and a weight around 345–365 g. Very light rackets are not always better: they can transmit more shock.'),
            ('Is a soft or hard padel racket better for the elbow?', 'Generally a soft or medium feel. Hard rackets give more power and precision but pass more vibration to the arm.'),
            ('Can a racket cure tennis elbow?', 'No. A comfortable racket can reduce strain, but persistent pain should be checked by a doctor or physiotherapist. Technique, grip size and an overgrip also make a difference.')],
           intro_extra='<p class="lg">This guide is general information, not medical advice.</p>')

    spool = [r for r in A if r.get('surface') in ('Rough', 'Rough 3D')]
    themed('best-padel-rackets-for-spin/', f'Best padel rackets for spin {yr}',
           f'Best Padel Rackets for Spin {yr}: Rough & 3D Faces | padelcoupon',
           f'The best padel rackets for spin in {yr}: rough and 3D textured faces that grip the ball for vibora, bandeja and kick smashes. Prices include 10% code PADEL10.',
           'A rough or 3D textured face grips the ball longer, which adds bite to viboras, bandejas and kick smashes. These are the best textured rackets in stock, ranked by spin, power and popularity.',
           spool, lambda r: sc(r, 'Spin') + sc(r, 'Power') * .4 + sc(r, 'Control') * .3, ('Spin', 'Power', 'Control'),
           [('Do rough padel rackets really add spin?', 'Yes. A textured face (sand, 3D relief or grit in the paint) grips the ball a little longer, which helps with cut shots. Technique still matters more than the face.'),
            ('Does the rough surface wear off?', 'Over months of play the texture slowly wears down, especially on sandy courts. 3D relief lasts longer than sand-coated finishes.'),
            ('Are spin rackets only for advanced players?', 'No, but they are most useful once you play bandejas and viboras regularly.')])

    hp = [r for r in A if 150 < r['priceCode'] <= 250]
    themed('best-padel-rackets-under-250/', f'Best padel rackets under €250 ({yr})',
           f'Best Padel Rackets Under €250 ({yr}): Best Value Carbon Rackets | padelcoupon',
           f'The best padel rackets between €150 and €250 with our 10% code: carbon rackets with pro-level specs without the top-end price. Updated daily.',
           'Between €150 and €250 you get carbon faces, refined cores and last season\'s top models at a big discount. These are the best all-round picks in that range today, with code PADEL10 already applied.',
           hp, lambda r: (sc(r, 'Power') + sc(r, 'Control') + sc(r, 'Comfort')) / 3 + sc(r, 'Value') * .3, ('Power', 'Control', 'Value'),
           [('Is a €250 padel racket worth it?', 'For regular intermediate and advanced players, yes: this range brings carbon faces and better cores. Beginners will not notice much difference over a €100–150 racket.'),
            ('Are last year\'s models a good deal?', 'Usually. Brands change little from one season to the next, and older collections are often 20–40% cheaper.')])
    return G


# ---------------------------------------------------------------- sapatilhas e sacos
def other_guides(prods):
    G = []
    yr = season()
    S = [p for p in prods if p['available'] and p['cat'] == 'shoes']
    B = [p for p in prods if p['available'] and p['cat'] == 'bags']
    pop = lambda x: popularity(x) + off(x) / 15 + min(len(x.get('sizes') or []), 8) / 4

    def sect(h, lst, start):
        return f'<h2>{E(h)}</h2>' + ''.join(item(start + i, x, 'Top pick' if i == 0 else '') for i, x in enumerate(lst))

    def famo(x):
        return ' '.join(re.sub(r'\b(20\d\d|black|white|blue|red|pink|green|grey|gray|navy|lilac|yellow|orange|purple|silver|gold|men|women|junior)\b', ' ', re.sub(r'^(padel )?(shoes|bag|backpack) ', '', x['name'].lower())).split()[:3])

    def top(pool, n):
        out, seen = [], set()
        for x in sorted([x for x in pool if len(x.get('sizes') or []) >= 3] or pool, key=lambda x: -pop(x)):
            if famo(x) in seen: continue
            seen.add(famo(x)); out.append(x)
            if len(out) == n: break
        return out
    men = top([x for x in S if x.get('sub') in ('Men', 'Unisex')], 6)
    wom = top([x for x in S if x.get('sub') == 'Women'], 5)
    picks = men + wom
    body = (f'<p class="lede">The padel shoes that sell best at PadelPROShop right now, with plenty of sizes in stock and the extra 10% from our code already applied. '
            f'Split into men\'s and women\'s picks.</p>{COUPON}' + sect('Best men\'s padel shoes', men, 1) + sect('Best women\'s padel shoes', wom, len(men) + 1) +
            '<div class="how"><b>What to look for</b><p>Pick a herringbone (spiga) sole for artificial grass with sand, which is most club courts; an omni sole suits sandier courts. '
            'Look for a reinforced toe if you drag your foot, and choose half a size up if you are between sizes or play with thick socks.</p></div>'
            '<p><a class="more" href="/padel-shoes/">Filter all padel shoes by your size →</a></p>')
    qa = [('Can I play padel in tennis shoes?', 'You can, but padel shoes have a herringbone sole made for artificial grass with sand, which grips better and protects your ankles in quick lateral moves.'),
          ('How do padel shoes fit?', 'Most brands fit true to size; Asics and Bullpadel can feel narrow. If you are between sizes, go half a size up.'),
          ('Does code PADEL10 work on shoes?', 'Yes, it takes 10% off everything at PadelPROShop, including shoes already on sale.')]
    G.append(dict(path='best-padel-shoes/', title=f'Best Padel Shoes {yr}: Men\'s & Women\'s Picks + 10% Code | padelcoupon',
                  desc=f'The best padel shoes for {yr} from Asics, Bullpadel, Head, adidas and more, with sizes in stock and today\'s prices including 10% code PADEL10.',
                  h1=f'Best padel shoes {yr}', body=body + faq_html(qa), ld=[list_ld(f'Best padel shoes {yr}', picks), faq_ld(qa)]))

    rb = top([x for x in B if x.get('sub') == 'Racket bag'], 5)
    bp = top([x for x in B if x.get('sub') == 'Backpack'], 4)
    picks = rb + bp
    body = (f'<p class="lede">The best padel racket bags and backpacks in stock at PadelPROShop, ranked by what sells most and today\'s discount, with code PADEL10 already applied.</p>{COUPON}'
            + sect('Best padel racket bags', rb, 1) + sect('Best padel backpacks', bp, len(rb) + 1) +
            '<div class="how"><b>Racket bag or backpack?</b><p>A racket bag (paletero) holds two or three rackets plus shoes and clothes in separate compartments, often with a thermal pocket that protects rackets from heat. '
            'A backpack is lighter and easier to carry by bike or on public transport, and usually fits one or two rackets.</p></div>'
            '<p><a class="more" href="/padel-bags/">See all padel bags →</a></p>')
    qa = [('Do I need a thermal racket bag?', 'If you leave your bag in a hot car or play in summer, yes: heat can soften the core and damage the racket. Most racket bags have a thermal compartment.'),
          ('Does code PADEL10 work on bags?', 'Yes, 10% off everything at PadelPROShop, sale items included.')]
    G.append(dict(path='best-padel-bags/', title=f'Best Padel Bags & Backpacks {yr} + 10% Code | padelcoupon',
                  desc=f'The best padel racket bags and backpacks for {yr} from Bullpadel, Nox, Head, adidas and more, with today\'s prices including 10% code PADEL10.',
                  h1=f'Best padel bags {yr}', body=body + faq_html(qa), ld=[list_ld(f'Best padel bags {yr}', picks), faq_ld(qa)]))
    return G


# ---------------------------------------------------------------- como escolher
def choose_guide(R):
    A = [r for r in R if r['available'] and not JR.search(r['name'])]
    yr = season()

    def ex(test, n=3):
        p = pick([r for r in A if test(r)], lambda r: 0, n)
        return ', '.join(f'<a href="/{pr.path_of(r)}">{E(r["name"])}</a> ({pr.eur(r["priceCode"])})' for r in p)
    body = f'''<div class="prose">
<p class="lede">Choosing a padel racket comes down to five things: your level, the shape, the balance, the weight and how soft or hard it feels. Here is what each one changes on court, with examples in stock today.</p>
{COUPON}
<h2>1. Start with your level</h2>
<p><b>Beginners</b> should look for a round racket with a soft feel and a large sweet spot: it forgives off-centre hits and is easy on the arm. Spending more than €100–150 rarely helps at this stage. Examples: {ex(lambda r: r['level'] == 'Beginner' and r['shape'] == 'Round')}.</p>
<p><b>Intermediate players</b> who play once or twice a week get the most from a teardrop racket with carbon or hybrid faces. Examples: {ex(lambda r: r['level'] == 'Intermediate' and r['shape'] == 'Teardrop')}.</p>
<p><b>Advanced players</b> can choose by style: stiff, head-heavy rackets for attack, or round control rackets for building points. Examples: {ex(lambda r: r['level'] == 'Advanced')}.</p>
<p><a href="/best-padel-rackets-for-beginners/">Best rackets for beginners</a> · <a href="/best-padel-rackets-for-intermediate-players/">intermediate</a> · <a href="/best-padel-rackets-for-advanced-players/">advanced</a></p>
<h2>2. Shape: round, teardrop or diamond</h2>
<div class="tw"><table class="t"><tr><th>Shape</th><th>Sweet spot</th><th>Best for</th></tr>
<tr><td><b>Round</b></td><td>Large, low in the head</td><td>Control, defence, beginners and players with arm problems</td></tr>
<tr><td><b>Teardrop</b></td><td>Medium, central</td><td>All-round players who want both power and control</td></tr>
<tr><td><b>Diamond</b></td><td>Small, high in the head</td><td>Attacking players who finish points with smashes</td></tr></table></div>
<p><a href="/best-control-padel-rackets/">Best control rackets</a> · <a href="/best-power-padel-rackets/">Best power rackets</a></p>
<h2>3. Balance</h2>
<p>Balance tells you where the weight sits. A <b>low balance</b> (towards the handle) makes the racket quicker and easier to manoeuvre at the net. A <b>high balance</b> (towards the head) adds power to smashes but tires the arm sooner. A <b>medium balance</b> is the safe middle ground for most players.</p>
<h2>4. Weight</h2>
<p>Most adult rackets weigh between 345 and 375 g. Lighter rackets (under 355 g) are quicker and suit juniors, many women and players with sensitive arms; heavier ones are more stable and hit harder but need a strong arm. Examples of light rackets: {ex(lambda r: (r['weightMax'] or 999) <= 355)}.</p>
<p><a href="/best-lightweight-padel-rackets/">Best lightweight rackets</a> · <a href="/best-padel-rackets-for-women/">Best rackets for women</a></p>
<h2>5. Feel and materials</h2>
<p>The <b>core</b> decides the feel: soft EVA or foam cores give comfort and ball output at low speed; hard EVA gives precision and power on fast balls but more vibration. <b>Faces</b> in fibreglass are softer and more forgiving; carbon (3K, 12K, 18K…) is stiffer and more precise. The K number is the carbon weave, not a measure of quality on its own.</p>
<p>If your elbow hurts after playing, see <a href="/best-padel-rackets-for-tennis-elbow/">rackets for tennis elbow</a>. If you play lots of viboras and bandejas, a rough face helps: <a href="/best-padel-rackets-for-spin/">rackets for spin</a>.</p>
<h2>6. Set a budget</h2>
<p>Last season's top models are often the best deal: brands change little from one year to the next and older collections drop 20–40%. Our code PADEL10 takes another 10% off at PadelPROShop.</p>
<p><a href="/best-padel-rackets-under-100/">Under €100</a> · <a href="/best-padel-rackets-under-150/">Under €150</a> · <a href="/best-padel-rackets-under-200/">Under €200</a> · <a href="/best-padel-rackets-under-250/">Under €250</a></p>
<h2>Still not sure?</h2>
<p>Use the <a href="/">racket finder</a>: filter by level, shape, weight and price, then compare two rackets side by side. Or start from our <a href="/best-padel-rackets/">best padel rackets {yr}</a>.</p>
</div>'''
    qa = [('What padel racket should a beginner buy?', 'A round racket with a soft feel, a low or medium balance and a weight around 350–365 g, usually for under €150.'),
          ('Is a heavier padel racket better?', 'Heavier rackets are more stable and powerful, but slower and harder on the arm. Most players are best served between 350 and 370 g.'),
          ('What does 12K or 18K carbon mean?', 'It is the number of carbon filaments per strand in the weave. Higher K usually feels stiffer, but the core and the build matter more.'),
          ('How long does a padel racket last?', 'Playing two or three times a week, most rackets lose some liveliness after a year or so, as the core softens with use.')]
    return dict(path='how-to-choose-a-padel-racket/', title=f'How to Choose a Padel Racket ({yr} Guide): Shape, Balance, Weight | padelcoupon',
                desc='How to choose a padel racket: level, shape, balance, weight, feel and budget explained simply, with examples in stock and 10% code PADEL10.',
                h1='How to choose a padel racket', body=body + faq_html(qa),
                ld=[{'@context': 'https://schema.org', '@type': 'Article', 'headline': 'How to choose a padel racket', 'dateModified': datetime.date.today().isoformat(),
                     'author': {'@type': 'Organization', 'name': 'padelcoupon'}, 'publisher': {'@type': 'Organization', 'name': 'padelcoupon'}}, faq_ld(qa)])


LISTS = []  # preenchido por paginas.py a partir de listas.LINKS
BRANDS = []  # preenchido por paginas.py a partir de marcas.brands
GUIDE_LINKS = [
    ('best-padel-rackets/', 'Best padel rackets', 'One winner per category: overall, value, control, power, level, comfort and spin'),
    ('how-to-choose-a-padel-racket/', 'How to choose a padel racket', 'Level, shape, balance, weight and feel explained simply'),
    ('best-padel-rackets-for-women/', 'Best padel rackets for women', 'Women\'s editions and light rackets'),
    ('best-padel-rackets-for-tennis-elbow/', 'Best rackets for tennis elbow', 'Soft, light and comfortable rackets'),
    ('best-padel-rackets-for-spin/', 'Best rackets for spin', 'Rough and 3D textured faces'),
    ('best-padel-rackets-under-250/', 'Best padel rackets under €250', 'Carbon rackets without the top-end price'),
    ('best-padel-shoes/', 'Best padel shoes', 'Men\'s and women\'s picks with sizes in stock'),
    ('best-padel-bags/', 'Best padel bags', 'Racket bags and backpacks'),
    ('pro-padel-rackets/', 'Pro players\' rackets', 'What Tapia, Coello, Galán and other pros play with'),
]
RANK_LINKS = [
    ('best-padel-rackets-for-beginners/', 'Rackets for beginners'), ('best-padel-rackets-for-intermediate-players/', 'Rackets for intermediate players'),
    ('best-padel-rackets-for-advanced-players/', 'Rackets for advanced players'), ('best-control-padel-rackets/', 'Control rackets'),
    ('best-power-padel-rackets/', 'Power rackets'), ('best-lightweight-padel-rackets/', 'Lightweight rackets'),
    ('best-padel-rackets-under-100/', 'Rackets under €100'), ('best-padel-rackets-under-150/', 'Rackets under €150'), ('best-padel-rackets-under-200/', 'Rackets under €200'),
]


SECT = [('Racket lists by style and level', ('style-level', 'style')), ('Racket lists by style and price', ('style-price',)),
        ('Racket lists by level and price', ('level-price', 'price')), ('Rackets by shape, feel and material', ('shape', 'feel', 'material')),
        ('Padel shoe lists', ('shoes-price', 'shoes-sub', 'shoes-level', 'shoes-brand')), ('Padel bag lists', ('bags-price', 'bags-type'))]


def lists_html():
    out = ''
    for t, gs in SECT:
        it = [(p, h, n) for p, h, g, n in LISTS if g in gs]
        if it:
            out += f'<section><h2>{E(t)}</h2><div class="gl">' + ''.join(f'<a href="/{p}"><b>{E(h[0].upper() + h[1:])}</b><span>{n} in stock</span></a>' for p, h, n in it) + '</div></section>'
    return out


def init_avg(R):
    for lvl in {r.get('level') for r in R} | {None}:
        grp = [pr.scores(r) for r in R if lvl is None or r.get('level') == lvl]
        AVG[lvl] = [round(sum(s[i] for s in grp if s[i] is not None) / max(1, sum(1 for s in grp if s[i] is not None)), 1) for i in range(len(pr.AXES))]


PLAYERS = []  # (nome, caminho) preenchido por paginas.py
HUBCSS = """
.hs{display:block;position:relative;margin:0;max-width:560px}.hs input{width:100%;box-sizing:border-box;font:16px Sora,system-ui,sans-serif;padding:14px 16px 14px 44px;border:1.5px solid #cfd8e3;border-radius:14px;background:#fff}
.hs svg{position:absolute;left:15px;top:50%;transform:translateY(-50%)}
.jn{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:22px 0 30px;padding-top:18px;border-top:1px solid #e3e8ef}.jn span{color:#5b6b7c;font-size:13px;font-weight:600;margin-right:4px}.jn a{background:#fff;color:#0f1b2d;border:1px solid #cfd8e3;border-radius:999px;padding:7px 14px;font-weight:600;font-size:14px;text-decoration:none;line-height:1.2}.jn a:hover{border-color:#0f1b2d;background:#f4f6f9}
@media(max-width:600px){.jn{gap:6px;margin:18px 0 24px;padding:16px 0 2px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.jn::-webkit-scrollbar{display:none}.jn a,.jn span{flex:none}.jn a{padding:6px 12px;font-size:13px}}
.hb{background:#fff;border:1px solid #dde3ea;border-radius:18px;padding:18px 20px;margin:12px 0}.hb h3{margin:0 0 4px;font-size:18px}.hb p{margin:0 0 12px;color:#5b6b7c;font-size:14px}
.ch{display:flex;gap:8px;flex-wrap:wrap}.ch a{border:1.5px solid #cfd8e3;border-radius:999px;padding:7px 14px;font-weight:600;font-size:14px;text-decoration:none;background:#fff}.ch a:hover{border-color:#0f1b2d}
.ch a.m{background:#d4f24a;border-color:#d4f24a}
.hg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.hg.h3{grid-template-columns:repeat(3,minmax(0,1fr))}.hg .hb{margin:0}.hg{margin:12px 0}
.sec{scroll-margin-top:16px;margin-top:34px}.sec>h2{margin:0 0 6px}
.nores{display:none;color:#5b6b7c}
.fd{background:#0f1b2d;color:#fff;border-radius:20px;padding:22px 24px;margin:6px 0 18px}.fd h2{margin:0 0 14px;font-size:20px;color:#fff}
.fs{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end}.fs label{display:flex;flex-direction:column;gap:5px;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#c9d3e2;flex:1 1 150px}
.fs label[hidden]{display:none}.fs select{font:600 16px Sora,system-ui,sans-serif;padding:12px 12px;border-radius:12px;border:0;background:#fff;color:#0f1b2d;min-height:48px}
.fr{margin-top:16px;background:#16263d;border-radius:14px;padding:16px 18px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}.fr b{display:block;font-size:18px}.fr small{color:#c9d3e2;font-size:14px}
.fr .go{margin-left:auto;background:#d4f24a;color:#0f1b2d;border-radius:12px;padding:12px 18px;font-weight:700;text-decoration:none;white-space:nowrap}
.fr .alt{flex-basis:100%;display:flex;gap:8px;flex-wrap:wrap;font-size:13px;color:#c9d3e2;align-items:center}.fr .alt a{color:#fff;border:1px solid #3a4c66;border-radius:999px;padding:5px 11px;text-decoration:none}
.ac{position:relative;max-width:560px;margin-top:16px}.ac ul{position:absolute;z-index:20;left:0;right:0;top:100%;margin:4px 0 0;padding:6px;list-style:none;background:#fff;border:1px solid #dde3ea;border-radius:14px;box-shadow:0 12px 30px rgba(15,27,45,.12)}
.ac li a{display:flex;justify-content:space-between;gap:10px;padding:10px 12px;border-radius:10px;text-decoration:none;font-size:15px}.ac li a:hover,.ac li a.on{background:#eef2f7}.ac li small{color:#5b6b7c;white-space:nowrap}
@media(max-width:760px){.fr .go{margin-left:0;width:100%;text-align:center}}
@media(max-width:1000px){.hg.h3{grid-template-columns:minmax(0,1fr)}}@media(max-width:760px){.hg{grid-template-columns:minmax(0,1fr)}}
"""


def hub():
    yr = season()
    have = {p for p, _, _, _ in LISTS} | {p for p, _ in RANK_LINKS} | {p for p, _, _ in GUIDE_LINKS} | {p for _, p in BRANDS} | {p for _, p in PLAYERS}

    def ch(items, main=None):
        out = ''.join(f'<a href="/{p}"{" class=m" if p == main else ""}>{E(t)}</a>' for t, p in items if p in have)
        return f'<div class="ch">{out}</div>' if out else ''

    def card(title, sub, items, main=None):
        c = ch(items, main)
        return f'<div class="hb" data-k="{E((title + " " + sub + " " + " ".join(t for t, _ in items)).lower())}"><h3>{E(title)}</h3><p>{E(sub)}</p>{c}</div>' if c else ''

    st = {'Control': ('control', 'best-control-padel-rackets/', 'Big sweet spot, placement over power.'),
          'Power': ('power', 'best-power-padel-rackets/', 'Head-heavy rackets to finish points.'),
          'All-round': ('all-round', 'best-all-round-padel-rackets/', 'A bit of both: the safe choice.')}
    lv = [('Beginners', 'beginners'), ('Intermediate', 'intermediate-players'), ('Advanced', 'advanced-players')]
    by_style = ''
    for name, (s_, top, sub) in st.items():
        items = [('All ' + name.lower(), top)] + [(l, f'best-{s_}-padel-rackets-for-{ls}/') for l, ls in lv] + [(f'Under €{p}', f'best-{s_}-padel-rackets-under-{p}/') for p in (100, 150, 200)]
        by_style += card(f'{name} rackets', sub, items, top)
    lvl_main = {'beginners': 'best-padel-rackets-for-beginners/', 'intermediate-players': 'best-padel-rackets-for-intermediate-players/', 'advanced-players': 'best-padel-rackets-for-advanced-players/'}
    by_level = ''
    for (l, ls), sub in zip(lv, ('Forgiving, comfortable and affordable.', 'Carbon and hybrid faces, by style.', 'Pro-level rackets by style.')):
        items = [('All levels' if False else f'All {l.lower()}', lvl_main[ls])] + [(f'Under €{p}', f'best-padel-rackets-for-{ls}-under-{p}/') for p in (100, 150, 200)] + \
                [(x, f'best-{st[x][0]}-padel-rackets-for-{ls}/') for x in st]
        by_level += card(f'Rackets for {l.lower()}' if l != 'Intermediate' else 'Rackets for intermediate players', sub, items, lvl_main[ls])
    price = card('By budget', 'The best rackets for your money, any style.', [('Under €50', 'best-padel-rackets-under-50/'), ('Under €100', 'best-padel-rackets-under-100/'), ('Under €150', 'best-padel-rackets-under-150/'),
                 ('Under €200', 'best-padel-rackets-under-200/'), ('Under €250', 'best-padel-rackets-under-250/')])
    more = card('By shape, feel and material', 'If you already know what you like.', [('Round', 'best-round-padel-rackets/'), ('Teardrop', 'best-teardrop-padel-rackets/'), ('Diamond', 'best-diamond-padel-rackets/'),
                ('Soft', 'best-soft-padel-rackets/'), ('Hard', 'best-hard-padel-rackets/'), ('Carbon', 'best-carbon-padel-rackets/'), ('Fibreglass', 'best-fibreglass-padel-rackets/'), ('Lightweight', 'best-lightweight-padel-rackets/')])
    needs = card('For a specific need', 'Women, sore elbow, spin…', [('For women', 'best-padel-rackets-for-women/'), ('For tennis elbow', 'best-padel-rackets-for-tennis-elbow/'), ('For spin', 'best-padel-rackets-for-spin/'),
                 ('Best of the year', 'best-padel-rackets/')], 'best-padel-rackets/')
    brands = card('By brand', 'Every model of each brand in stock.', [(b, p) for b, p in BRANDS] + [('All brands', 'padel-racket-brands/')])
    shoes_b = [(t.replace('Best ', '').replace(' padel shoes', ''), p) for p, t, g, n in LISTS if g == 'shoes-brand']
    shoes = (card('Padel shoes by budget and gender', 'Sizes in stock, prices with the code.', [('Best padel shoes', 'best-padel-shoes/'), ('Under €50', 'best-padel-shoes-under-50/'), ('Under €100', 'best-padel-shoes-under-100/'),
              ("Men's", 'best-mens-padel-shoes/'), ("Men's under €100", 'best-mens-padel-shoes-under-100/'), ("Women's", 'best-womens-padel-shoes/'), ("Women's under €100", 'best-womens-padel-shoes-under-100/'),
              ('For beginners', 'best-padel-shoes-for-beginners/')], 'best-padel-shoes/') +
             card('Padel shoes by brand', '', [(t[0].upper() + t[1:], p) for t, p in shoes_b]))
    bags = card('Padel bags', 'Racket bags and backpacks.', [('Best padel bags', 'best-padel-bags/'), ('Under €50', 'best-padel-bags-under-50/'), ('Under €100', 'best-padel-bags-under-100/'),
                ('Backpacks', 'best-padel-backpacks/'), ('Racket bags', 'best-padel-racket-bags/')], 'best-padel-bags/')
    pros = card("Pro players' rackets", 'What the pros play with, and the easier versions.', [(n, p) for n, p in PLAYERS] + [('All players', 'pro-padel-rackets/')])
    learn = card('Learn', 'Short, practical guides.', [('How to choose a padel racket', 'how-to-choose-a-padel-racket/'), ('Best padel rackets of the year', 'best-padel-rackets/')])
    import json as _j
    titles = {p: h[0].upper() + h[1:] for p, h, _, _ in LISTS}
    counts = {p: n for p, _, _, n in LISTS}
    titles.update({p: 'Best padel rackets: ' + t.lower() for p, t in RANK_LINKS})
    titles.update({p: t for p, t, _ in GUIDE_LINKS})
    titles.update({p: f'{b} padel rackets' for b, p in BRANDS})
    titles.update({p: f"{n}'s padel racket" for n, p in PLAYERS})
    pages = [{'p': p, 't': t, 'n': counts.get(p)} for p, t in titles.items() if p in have]
    srch = ('<div class="fd" id="finder"><h2>What are you looking for?</h2><div class="fs">'
            '<label>I need<select id="f-what"><option value="r">Padel rackets</option><option value="s">Padel shoes</option><option value="b">Padel bags</option></select></label>'
            '<label id="l-lv">My level<select id="f-lv"><option value="">Any level</option><option value="beginners">Beginner</option><option value="intermediate-players">Intermediate</option><option value="advanced-players">Advanced</option></select></label>'
            '<label id="l-st">I want<select id="f-st"><option value="">Any style</option><option value="control">Control</option><option value="power">Power (attack)</option><option value="all-round">All-round</option></select></label>'
            '<label id="l-for" hidden>For<select id="f-for"><option value="">Anyone</option><option value="mens">Men</option><option value="womens">Women</option><option value="beg">Beginners</option></select></label>'
            '<label id="l-bt" hidden>Type<select id="f-bt"><option value="">Any</option><option value="backpacks">Backpack</option><option value="racket-bags">Racket bag</option></select></label>'
            '<label>Budget<select id="f-pr"><option value="">No limit</option><option value="50">Up to €50</option><option value="100">Up to €100</option><option value="150">Up to €150</option><option value="200">Up to €200</option></select></label>'
            '</div><div class="fr" id="f-res" aria-live="polite"></div></div>'
            '<div class="ac"><label class="hs"><span style="position:absolute;left:-9999px">Search the guides</span><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#5b6b7c" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
            '<input id="gq" type="search" placeholder="Search: control, women, 100, Coello…" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="gql"></label><ul id="gql" role="listbox" hidden></ul></div>'
            '<nav class="jn" aria-label="Sections"><span>Jump to</span><a href="#rackets">Rackets</a><a href="#shoes">Shoes</a><a href="#bags">Bags</a><a href="#pros">Pro players</a><a href="#learn">Learn</a></nav>'
            '<script>window.GPAGES=' + _j.dumps(pages, ensure_ascii=False).replace('</', '<\\/') + ';</script>')
    body = (f'<style>{HUBCSS}</style><p class="lede">Pick what you are looking for: every list shows the products in stock today at PadelPROShop, with our 10% code already applied, and is rebuilt every morning.</p>' + srch +
            f'<section class="sec" id="rackets"><h2>Padel rackets</h2><p>Start with your playing style or your level.</p><h3 style="margin:18px 0 0">By playing style</h3><div class="hg h3">{by_style}</div><h3 style="margin:18px 0 0">By level</h3><div class="hg h3">{by_level}</div><h3 style="margin:18px 0 0">More ways to choose</h3><div class="hg">{price}{more}</div><div class="hg">{needs}{brands}</div></section>'
            f'<section class="sec" id="shoes"><h2>Padel shoes</h2><div class="hg">{shoes}</div></section>'
            f'<section class="sec" id="bags"><h2>Padel bags</h2>{bags}</section>'
            f'<section class="sec" id="pros"><h2>Pro players</h2>{pros}</section>'
            f'<section class="sec" id="learn"><h2>Learn</h2>{learn}</section>'
            """<script>(function(){var P={},$=function(i){return document.getElementById(i)};GPAGES.forEach(function(x){P[x.p]=x});
function has(p){return P[p]?p:null}
function cands(){var w=$('f-what').value,lv=$('f-lv').value,st=$('f-st').value,pr=$('f-pr').value,fo=$('f-for').value,bt=$('f-bt').value,c=[];
if(w==='r'){var pl=pr==='50'?['50']:pr?[pr]:[];
 if(st&&lv)c.push('best-'+st+'-padel-rackets-for-'+lv+'/');
 if(lv&&pr)c.push('best-padel-rackets-for-'+lv+'-under-'+pr+'/');
 if(st&&pr)c.push('best-'+st+'-padel-rackets-under-'+pr+'/');
 if(st&&lv)c.push('best-'+st+'-padel-rackets-for-'+lv+'/');
 if(lv)c.push('best-padel-rackets-for-'+lv+'/');
 if(st)c.push('best-'+st+'-padel-rackets/');
 if(pr)c.push('best-padel-rackets-under-'+pr+'/');
 c.push('best-padel-rackets/')}
else if(w==='s'){if(fo==='beg')c.push('best-padel-shoes-for-beginners/');
 if(fo&&fo!=='beg'&&pr)c.push('best-'+fo+'-padel-shoes-under-'+pr+'/');
 if(fo&&fo!=='beg')c.push('best-'+fo+'-padel-shoes/');
 if(pr)c.push('best-padel-shoes-under-'+pr+'/');c.push('best-padel-shoes/')}
else{if(bt)c.push('best-padel-'+bt+'/');if(pr)c.push('best-padel-bags-under-'+pr+'/');c.push('best-padel-bags/')}
var out=[];c.forEach(function(p){if(has(p)&&out.indexOf(p)<0)out.push(p)});return out}
function show(){var w=$('f-what').value;$('l-lv').hidden=$('l-st').hidden=w!=='r';$('l-for').hidden=w!=='s';$('l-bt').hidden=w!=='b';
var c=cands(),r=$('f-res');if(!c.length){r.innerHTML='';return}var b=P[c[0]];
if(w==='r'&&$('f-lv').value&&$('f-st').value&&$('f-pr').value){var lvn={'beginners':'beginner','intermediate-players':'intermediate','advanced-players':'advanced'}[$('f-lv').value];
var t=$('f-st').options[$('f-st').selectedIndex].text.replace(' (attack)','').toLowerCase()+' rackets for '+lvn+' players up to €'+$('f-pr').value;
r.innerHTML='<div><small>Your search</small><b>'+t[0].toUpperCase()+t.slice(1)+'</b><small>All matching rackets in stock, with prices including code PADEL10</small></div><a class="go" href="/?level='+lvn+'&style='+$('f-st').value+'&price='+$('f-pr').value+'">Show me →</a>'+
'<div class="alt">Ranked lists: '+c.slice(0,3).map(function(p){return '<a href="/'+p+'">'+P[p].t+'</a>'}).join('')+'</div>';return}
var exact=(w!=='r')||(!!$('f-lv').value+!!$('f-st').value+!!$('f-pr').value<3)||false;
r.innerHTML='<div><small>Your list</small><b>'+b.t+'</b>'+(b.n?'<small>'+b.n+' in stock today · prices with code PADEL10</small>':'')+'</div><a class="go" href="/'+b.p+'">Show me →</a>'+
(c.length>1?'<div class="alt">Also: '+c.slice(1,4).map(function(p){return '<a href="/'+p+'">'+P[p].t+'</a>'}).join('')+'</div>':'')}
['f-what','f-lv','f-st','f-pr','f-for','f-bt'].forEach(function(i){$(i).addEventListener('change',show)});show();
var q=$('gq'),ul=$('gql'),sel=-1;function norm(t){return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace('€','')}
q.addEventListener('input',function(){var w=norm(q.value).split(/\\s+/).filter(Boolean);sel=-1;if(!w.length){ul.hidden=true;q.setAttribute('aria-expanded','false');return}
var m=GPAGES.map(function(x){var t=norm(x.t+' '+x.p.replace(/-/g,' '));var s=0;for(var i=0;i<w.length;i++){if(t.indexOf(w[i])<0)return null;s+=t.indexOf(w[i])}return [s+(x.t.length/100),x]}).filter(Boolean).sort(function(a,b){return a[0]-b[0]}).slice(0,8);
ul.innerHTML=m.length?m.map(function(z){var x=z[1];return '<li role="option"><a href="/'+x.p+'"><span>'+x.t+'</span>'+(x.n?'<small>'+x.n+' in stock</small>':'')+'</a></li>'}).join(''):'<li style="padding:10px 12px;color:#5b6b7c">No guide matches. Try another word.</li>';
ul.hidden=false;q.setAttribute('aria-expanded','true')});
q.addEventListener('keydown',function(e){var a=ul.querySelectorAll('a');if(!a.length)return;if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach(function(x,i){x.classList.toggle('on',i===sel)})}
else if(e.key==='Enter'){location.href=a[Math.max(sel,0)].href}else if(e.key==='Escape'){ul.hidden=true}});
document.addEventListener('click',function(e){if(!e.target.closest('.ac'))ul.hidden=true})})();</script>""")
    return dict(path='guides/', title=f'Padel Buying Guides {yr}: Rackets, Shoes & Bags | padelcoupon',
                desc='Find the right padel racket, shoes or bag: lists by style, level and budget, pro players\' rackets and buying guides, all updated daily with 10% code PADEL10.',
                h1='Padel buying guides', body=body, ld=[])


def build(cat):
    global AVG
    R = cat['rackets']
    for lvl in {r.get('level') for r in R} | {None}:
        grp = [pr.scores(r) for r in R if lvl is None or r.get('level') == lvl]
        AVG[lvl] = [round(sum(s[i] for s in grp if s[i] is not None) / max(1, sum(1 for s in grp if s[i] is not None)), 1) for i in range(len(pr.AXES))]
    G = racket_guides(R) + other_guides(cat.get('products', [])) + [choose_guide(R), hub()]
    paths = []
    for g in G:
        crumbs = [('padelcoupon', '/')] + ([] if g['path'] == 'guides/' else [('Guides', '/guides/')])
        out = P = os.path.join(pr.BASE, 'site', g['path'])
        shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(shell(g['path'], g['title'], g['desc'], g['h1'], g['body'], g['ld'], crumbs))
        paths.append(g['path'])
    return paths


if __name__ == '__main__':
    cat = json.load(open(os.path.join(pr.BASE, 'site', 'catalog.json'), encoding='utf-8'))
    print(build(cat))
