"""Nomes curtos e limpos a partir do nome da loja."""
import re
PLAYERS = {'tapia': 'Agustín Tapia', 'galán': 'Ale Galán', 'galan': 'Ale Galán', 'coello': 'Arturo Coello', 'lebron': 'Juan Lebrón', 'lebrón': 'Juan Lebrón', 'stupaczuk': 'Franco Stupaczuk', 'yanguas': 'Mike Yanguas', 'ortega': 'Marta Ortega', 'osoro': 'Aranzazu Osoro', 'augsburger': 'Leo Augsburger', 'gutiérrez': 'Sanyo Gutiérrez', 'sanz': 'Jon Sanz', 'garrido': 'Javi Garrido', 'araujo': 'Sofia Araujo', 'edu alonso': 'Edu Alonso', 'bea gonz': 'Bea González', 'arce': 'Maxi Arce', 'álex ruiz': 'Álex Ruiz', 'navarro': 'Paquito Navarro', 'chozas': 'Alex Chozas'}
CASE = {'adidas': 'adidas', 'nox': 'NOX', 'head': 'HEAD', 'lok': 'LOK', 'starvie': 'StarVie', 'star vie': 'StarVie'}


def clean(r):
    n = re.sub(r'\(.*?\)', ' ', r['name']); low = n.lower(); by = None
    for k, v in PLAYERS.items():
        if k in low and not (k == 'coello' and r['brand'].lower() == 'head'): by = v
    n = re.sub(r'\bby\b.*?(?=20\d\d|$)', ' ', n, flags=re.I)
    if by:
        for w in by.split() + ['Agustin', 'Lebron', 'Galan', 'Martha', 'A.', 'F.', 'Gonzalez', 'Alex']: n = re.sub(r'(?<!\w)' + re.escape(w) + r'(?!\w)', ' ', n, flags=re.I)
    n = re.sub(r'\b(padel racket|padel|pala|racket)\b', ' ', n, flags=re.I); n = re.sub(r'\s+', ' ', n).strip(' -')
    b = CASE.get(r['brand'].lower(), r['brand']); n = re.sub('^' + re.escape(r['brand']), b, n, flags=re.I)
    if not n.lower().startswith(b.lower()): n = b + ' ' + n
    rest = [w for w in n[len(b):].split() if not re.fullmatch(r'20\d\d|v\d|\d+K', w, flags=re.I)]
    return dict(title=n, by=by, name=' '.join([b] + rest[:2]) if len(' '.join(rest[:2])) <= 11 else ' '.join([b] + rest[:1]))
