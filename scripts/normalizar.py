"""Normaliza as especificações das raquetes individuais e gera o catálogo do site.

Entrada:  dados/raquetes_raw.json  (produto, variantes, descrições ES/PT/EN, tabelas de detalhes PT/EN)
Saídas:   site/catalog.json        (dados usados pelo site, em inglês)
          dados/normalizacao.csv   (valor original -> valor normalizado, por campo)
          dados/revisao.csv        (casos duvidosos para rever à mão)
Uso:      python scripts/normalizar.py   (a partir da pasta padel-site)
"""
import json, re, html, csv, collections, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)
DISCOUNT = 0.10
CODE = 'PADELPT'


def text(h):
    h = h or ''
    h = re.sub(r'<br\s*/?>|</(p|li|h\d|tr|div|td|th)>', '\n', h, flags=re.I)
    h = re.sub(r'<[^>]+>', '', h)
    return html.unescape(h).replace('\xa0', ' ')


def block(t):
    """Linhas 'Rótulo: valor' da descrição -> {rótulo em minúsculas: valor}"""
    d = {}
    for m in re.finditer(r'^\s*([^\n:]{2,32}?)\s*:\s*(\S[^\n]*)$', t, re.M):
        d.setdefault(m.group(1).strip().lower(), m.group(2).strip())
    return d


def first(d, *keys):
    for k in keys:
        if k in d:
            return d[k]
    return None

# ---------------------------------------------------------------- campos da tabela

def n_shape(v):
    s = (v or '').lower()
    if re.search(r'diam', s): return 'Diamond'
    if re.search(r'round|redond', s): return 'Round'
    if re.search(r'tear|l[áa]grima', s): return 'Teardrop'
    if re.search(r'geom', s): return 'Geometric'
    return None


def n_level(v):
    s = (v or '').lower()
    if re.search(r'beginner|introduc|iniciaci', s): return 'Beginner'
    if re.search(r'intermedi', s): return 'Intermediate'
    if re.search(r'advanced|avanzad', s): return 'Advanced'
    return None


def n_weight(v):
    s = (v or '').lower().replace(',', '.')
    nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', s)]
    if not nums: return None
    if 'oz' in s: nums = [round(x * 28.3495) for x in nums]
    nums = [int(round(x)) for x in nums if 250 <= x <= 420]
    if not nums: return None
    return [min(nums), max(nums)]


def n_face(v):
    s = (v or '').lower()
    if not s: return None, None
    k = re.search(r'(\d+)\s*k\b', s)
    k = int(k.group(1)) if k else None
    if re.search(r'hybrid|dual weave|carbon \+|carbon and', s): g = 'Hybrid'
    elif re.search(r'alumin|alum\b', s) and re.search(r'glass', s): g = 'Fibreglass'
    elif re.search(r'alumin|alum\b|alumizado', s): g = 'Aluminised carbon'
    elif re.search(r'glass|fibra de vidrio|flex fiber|fibrix', s): g = 'Fibreglass'
    elif re.search(r'carbon|carbono', s): g = 'Carbon'
    else: g = None
    return g, k


def n_core(v):
    s = (v or '').lower()
    if not s: return None
    if 'foam' in s: return 'Foam'
    if re.search(r'soft|flex|low density|cloud|blanda', s): return 'Soft EVA'
    if re.search(r'hard|hrd|firm|high density|h-eva|power\+|dura\b', s): return 'Hard EVA'
    if re.search(r'mid|medium|media|average|balance|multi', s): return 'Medium EVA'
    return 'EVA'


def n_surface(v):
    s = (v or '').lower()
    if not s: return None
    if re.search(r'3d', s): return 'Rough 3D'
    if re.search(r'smooth|lisa', s): return 'Smooth'
    if re.search(r'rough|rugos|spin|gritt', s): return 'Rough'
    return None  # ex.: Smart Holes (padrão de furos, não acabamento)


def n_frame(v):
    s = (v or '').lower()
    if not s: return None
    if re.search(r'h[íi]brid', s): return 'Hybrid'
    if re.search(r'glass', s): return 'Fibreglass'
    if re.search(r'carbon', s): return 'Carbon'
    return None

# ---------------------------------------------------------------- campos da descrição (ES = original)

BAL = {'bajo': 'Low', 'medio-bajo': 'Medium-low', 'medio bajo': 'Medium-low', 'medio': 'Medium', 'equilibrado': 'Medium',
       'medio-alto': 'Medium-high', 'medio alto': 'Medium-high', 'alto': 'High', 'elevado': 'High', 'muy alto': 'High',
       'en la cabeza': 'High', 'cabeza': 'High', 'mano': 'Low', 'en el mango': 'Low'}
BAL_RE = re.compile(r'balance\s+(muy alto|medio[- ]alto|medio[- ]bajo|medio|bajo|alto|equilibrado|elevado)', re.I)


def n_balance(es_block, es_text):
    v = first(es_block, 'balance', 'equilibrio')
    if v:
        s = v.lower()
        for k in sorted(BAL, key=len, reverse=True):
            if re.search(r'\b' + k + r'\b', s):
                return BAL[k], 'description', None
        mm = re.search(r'(\d{3})\s*mm', s)
        if mm:
            x = int(mm.group(1))
            return ('Low' if x < 255 else 'Medium' if x < 265 else 'High'), 'description', None
    found = [BAL[m.group(1).lower()] for m in BAL_RE.finditer(es_text)]
    if found:
        c = collections.Counter(found)
        doubt = None if len(c) == 1 else 'texto refere vários balances: ' + ', '.join(c)
        return c.most_common(1)[0][0], 'text', doubt
    return None, None, None


def feel_from(s):
    s = s.lower().replace(',', '.')
    m = re.search(r'(\d+(?:\.\d)?)\s*/\s*10', s)
    if m:
        x = float(m.group(1))
        return 'Soft' if x <= 4 else 'Medium' if x < 7 else 'Hard'
    if re.search(r'blando|suave|soft', s): return 'Soft'
    if re.search(r'medio|intermedio|equilibrado', s): return 'Medium'
    if re.search(r'duro|firme|seco|r[íi]gido|hard', s): return 'Hard'
    return None


FEEL_RE = re.compile(r'(tacto|dureza|sensaci[óo]n)\s*:?\s*(?:de\s+)?(\d+(?:[.,]\d)?\s*/\s*10|duro|blando|medio|suave|firme|intermedio|seco)', re.I)
CORE_FEEL = {'Soft EVA': 'Soft', 'Foam': 'Soft', 'Medium EVA': 'Medium', 'Hard EVA': 'Hard'}


def n_feel(es_block, es_text, core):
    v = first(es_block, 'tacto', 'sensación', 'dureza', 'feel')
    if v and feel_from(v):
        return feel_from(v), 'description', None
    found = [feel_from(m.group(2)) for m in FEEL_RE.finditer(es_text)]
    found = [f for f in found if f]
    if found:
        c = collections.Counter(found)
        doubt = None if len(c) == 1 else 'texto refere vários toques: ' + ', '.join(c)
        return c.most_common(1)[0][0], 'text', doubt
    if core in CORE_FEEL:
        return CORE_FEEL[core], 'deduced from core', None
    return None, None, None


def style_from(s):
    s = s.lower()
    pw, ct, ar = bool(re.search(r'potencia|ofensiv|ataque|agresiv|power', s)), bool(re.search(r'control|defensiv', s)), bool(re.search(r'polivalen|vers[áa]til|equilibr|h[íi]brid|allround|multiuso', s))
    if ar or (pw and ct): return 'All-round'
    if pw: return 'Power'
    if ct: return 'Control'
    return None


SHAPE_STYLE = {'Round': 'Control', 'Teardrop': 'All-round', 'Diamond': 'Power'}


def n_style(es_block, shape):
    v = first(es_block, 'tipo de juego', 'perfil de juego', 'estilo de juego')
    if v and style_from(v):
        return style_from(v), 'description', None
    if shape in SHAPE_STYLE:
        return SHAPE_STYLE[shape], 'deduced from shape', None
    return None, None, ('forma geométrica: tipo de jogo por definir' if shape == 'Geometric' else None)


# ---------------------------------------------------------------- pesquisa e estimativas
# dados/pesquisa.json: [{"match": "regex sobre o nome", "fields": {...}, "note": "...", "sources": ["url", ...]}]
# a primeira entrada que corresponde ao nome é aplicada (variantes de cor/edição do mesmo modelo apanham a mesma pesquisa)
FIELDS = ['shape', 'level', 'weightMin', 'weightMax', 'faces', 'core', 'surface', 'frame', 'balance', 'style', 'feel']


def apply_research(rec, res):
    if not res:
        return
    changed = False
    for f, v in res.get('fields', {}).items():
        if f not in FIELDS or v in (None, ''):
            continue
        key = 'weight' if f.startswith('weight') else f
        if rec.get(f) is None or str(rec['src'].get(key, '')).startswith('deduced'):
            rec[f] = v
            rec['src'][key] = 'research'
            changed = True
    if changed and res.get('note'):
        rec['note'] = res['note']
        rec['noteSrc'] = res.get('sources', [])


BAL_SHAPE = {'Round': 'Low', 'Teardrop': 'Medium', 'Diamond': 'High'}
FRAME_FACE = {'Carbon': 'Carbon', 'Aluminised carbon': 'Carbon', 'Hybrid': 'Carbon', 'Fibreglass': 'Fibreglass'}


def fill_gaps(rec):
    """Nenhum campo fica vazio: o que falta é estimado e marcado como tal."""
    def put(f, v, why, key=None):
        if rec.get(f) is None:
            rec[f] = v
            rec['src'][key or f] = 'deduced ' + why
    put('shape', 'Teardrop', '(most common all-round shape)')
    put('level', 'Intermediate', '(level not published)')
    if rec.get('weightMin') is None:
        rec['weightMin'], rec['weightMax'] = 355, 370
        rec['src']['weight'] = 'deduced (typical adult racket weight)'
    put('faces', 'Fibreglass' if rec['price'] < 100 else 'Carbon', 'from the price range')
    put('core', 'EVA', '(most common core)')
    put('balance', BAL_SHAPE.get(rec['shape'], 'Medium'), 'from shape')
    put('feel', CORE_FEEL.get(rec['core'], 'Medium'), 'from core')
    put('style', SHAPE_STYLE.get(rec['shape'], 'All-round'), 'from shape')
    put('surface', 'Smooth', '(rough faces are normally advertised)')
    put('frame', FRAME_FACE.get(rec['faces'], 'Carbon'), 'from faces')


def year(r):
    pt = dict(r.get('detalhes_pt') or [])
    if pt.get('Coleção'): return pt['Coleção']
    m = re.search(r'(20\d\d)', r['title_es'])
    return m.group(1) if m else None

# ---------------------------------------------------------------- main

def main():
    research = json.load(open(P('dados', 'pesquisa.json'), encoding='utf-8')) if os.path.exists(P('dados', 'pesquisa.json')) else []
    R = [r for r in json.load(open(P('dados', 'raquetes_raw.json'), encoding='utf-8')) if r.get('title_en')]
    rank = json.load(open(P('dados', 'mais_vendidos.json'), encoding='utf-8')) if os.path.exists(P('dados', 'mais_vendidos.json')) else {}
    norm = collections.defaultdict(collections.Counter)
    review, out = [], []
    for r in R:
        tb = dict(r.get('detalhes_en') or [])
        es_t = text(r['body_es']); es_b = block(es_t)
        shape = n_shape(tb.get('Shape')); level = n_level(tb.get('Game level'))
        weight = n_weight(tb.get('Weight')); face, k = n_face(tb.get('Face material'))
        core = n_core(tb.get('Rubber')); surface = n_surface(tb.get('Surface')); frame = n_frame(tb.get('Frame'))
        # fallback para a descrição quando a tabela não tem o campo
        src = {}
        if not shape and n_shape(first(es_b, 'forma', 'formato')): shape = n_shape(first(es_b, 'forma', 'formato')); src['shape'] = 'description'
        if not weight and n_weight(first(es_b, 'peso')): weight = n_weight(first(es_b, 'peso')); src['weight'] = 'description'
        if not core and first(es_b, 'núcleo', 'goma'): core = n_core(first(es_b, 'núcleo', 'goma')); src['core'] = 'description'
        if not face and first(es_b, 'caras', 'cara', 'superficie de golpeo'):
            face, k = n_face(first(es_b, 'caras', 'cara', 'superficie de golpeo')); src['faces'] = 'description'
        balance, bsrc, bd = n_balance(es_b, es_t)
        feel, fsrc, fd = n_feel(es_b, es_t, core)
        style, ssrc, sd = n_style(es_b, shape)
        for f, raw, val in [('Shape', tb.get('Shape'), shape), ('Game level', tb.get('Game level'), level), ('Weight', tb.get('Weight'), weight),
                            ('Face material', tb.get('Face material'), face), ('Rubber', tb.get('Rubber'), core),
                            ('Surface', tb.get('Surface'), surface), ('Frame', tb.get('Frame'), frame)]:
            if raw: norm[(f, raw)][json.dumps(val, ensure_ascii=False) if isinstance(val, list) else (val or '(sem valor)')] += 1
        v = r['variants'][0]
        price = float(v['price']); rrp = max(price, float(v['compare_at_price'] or 0))
        rec = {
            'id': r['id'], 'rank': rank.get(r['handle_en']), 'brand': r['vendor'], 'name': r['title_en'].replace(' Padel Racket', ''),
            'url': 'https://padelproshop.com/en/products/' + r['handle_en'],
            'buy': f'https://padelproshop.com/discount/{CODE}?redirect=/en/products/' + r['handle_en'],
            'img': (r['images'] or [None])[0], 'imgLocal': f"img/{r['id']}.webp" if os.path.exists(P('site', 'img', f"{r['id']}.webp")) else None, 'available': any(x['available'] for x in r['variants']),
            'price': price, 'rrp': rrp, 'priceCode': round(price * (1 - DISCOUNT), 2),
            'year': year(r),
            'shape': shape, 'level': level, 'weightMin': weight[0] if weight else None, 'weightMax': weight[1] if weight else None,
            'faces': face, 'facesK': k, 'facesRaw': tb.get('Face material'), 'core': core, 'coreRaw': re.sub(r'\bEve\b', 'EVA', tb.get('Rubber') or '', flags=re.I) or None,
            'surface': surface, 'surfaceRaw': tb.get('Surface'), 'frame': frame,
            'balance': balance, 'style': style, 'feel': feel,
            'src': {**src, **({'balance': bsrc} if bsrc else {}), **({'style': ssrc} if ssrc else {}), **({'feel': fsrc} if fsrc else {})},
        }
        apply_research(rec, next((e for e in research if re.search(e['match'], rec['name'], re.I)), None))
        out.append(rec)
        link = rec['url']
        for campo, d in [('balance', bd), ('feel', fd), ('style', sd)]:
            if d: review.append([rec['name'], campo, d, link])
        for campo in ['shape', 'level', 'weightMin', 'faces', 'core', 'surface']:
            if rec[campo] is None:
                raw = {'shape': tb.get('Shape'), 'level': tb.get('Game level'), 'weightMin': tb.get('Weight'), 'faces': tb.get('Face material'),
                       'core': tb.get('Rubber'), 'surface': tb.get('Surface')}[campo]
                review.append([rec['name'], campo, f'sem valor (original: {raw!r})', link])
    for x in out:
        fill_gaps(x)
    promo = None
    if os.path.exists(P('dados', 'promocao.json')):
        pr = json.load(open(P('dados', 'promocao.json'), encoding='utf-8'))
        import datetime
        if pr['start'] <= datetime.date.today().isoformat() <= pr['end']:
            ids, top = set(pr['rackets_ids']), pr['top_ids']
            for x in out: x['promo'] = x['id'] in ids
            promo = {'name': pr['name'], 'start': pr['start'], 'end': pr['end'], 'url': pr['url'], 'top': [i for i in top if any(x['id'] == i for x in out)]}
    out.sort(key=lambda x: (not x['available'], -x['price']))
    os.makedirs(P('site'), exist_ok=True)
    import datetime
    picks = json.load(open(P('dados', 'destaques.json'), encoding='utf-8')) if os.path.exists(P('dados', 'destaques.json')) else {}
    meta = {'code': CODE, 'discount': DISCOUNT, 'count': len(out), 'updated': datetime.date.today().isoformat(), 'promo': promo, 'picks': picks}
    payload = json.dumps({'meta': meta, 'rackets': out}, ensure_ascii=False, separators=(',', ':'))
    open(P('site', 'catalog.json'), 'w', encoding='utf-8').write(payload)
    # cópia em .js para o index.html funcionar aberto diretamente do disco (file://)
    open(P('site', 'catalog.js'), 'w', encoding='utf-8').write('window.CATALOG=' + payload + ';')
    with open(P('dados', 'normalizacao.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh, delimiter=';'); w.writerow(['campo', 'valor_original', 'valor_normalizado', 'n_raquetes'])
        for (f, raw), c in sorted(norm.items()):
            for val, n in c.items(): w.writerow([f, raw, val, n])
    with open(P('dados', 'revisao.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh, delimiter=';'); w.writerow(['raquete', 'campo', 'problema', 'url']); w.writerows(review)
    # resumo
    print('raquetes', len(out), 'disponíveis', sum(x['available'] for x in out))
    for f in ['shape', 'level', 'weightMin', 'faces', 'core', 'surface', 'frame', 'balance', 'style', 'feel']:
        c = collections.Counter(x[f] for x in out if f != 'weightMin')
        print(f, 'preenchido', sum(x[f] is not None for x in out), dict(c) if f != 'weightMin' else '')
    for f in ['balance', 'style', 'feel']:
        print(f, 'origem', dict(collections.Counter(x['src'].get(f) for x in out)))
    print('revisão', len(review))


if __name__ == '__main__':
    main()
