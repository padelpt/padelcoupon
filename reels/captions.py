"""Descrições: nunca começam pela vencedora, sem piadas; modelo e preços depois dos pontos."""
import re
E = lambda p: f'€{p:.2f}'
FOOT = '🔒 PADEL10 is exclusive to PadelPROShop: 10% off, link in bio'


def tags(rk):
    t = ['padel', 'padelracket', 'padellovers'] + [re.sub(r'\W', '', r['name'].split()[0].lower()) for r in rk[:2]]
    return ' '.join('#' + x for x in dict.fromkeys(t))


SHAPE = {'Round': 'The round shape puts the sweet spot in the centre, so it forgives more and helps you place the ball.',
         'Teardrop': 'The teardrop shape sits between round and diamond: enough punch at the net without giving up control at the back.',
         'Diamond': 'The diamond shape moves the weight towards the head, which adds power on smashes and asks for cleaner technique.'}
FEEL = {'Soft': 'a soft feel that is easy on the arm', 'Medium': 'a medium feel, neither too soft nor too stiff', 'Hard': 'a firm feel for players who hit hard'}


def about(r):
    """Duas ou três frases sobre a raquete, só com o que está na ficha."""
    s = r.get('spec') or {}; t = [SHAPE[s['shape']]] if s.get('shape') in SHAPE else []
    f = s.get('faces'); f = f"{s['facesK']}K {f.lower()}" if f and s.get('facesK') else (f or '').lower()
    if f and s.get('feel') in FEEL: t.append(f"{f[0].upper() + f[1:]} faces and {FEEL[s['feel']]}.")
    if s.get('weightMin') and s.get('weightMax'): t.append(f"Weight: {s['weightMin']}-{s['weightMax']} g.")
    return ' '.join(t)


def make(game, theme, rk, win, date, hora=20, quiz=None):
    end = f'Partner code. Price checked {date}.'; r = rk[win]; by = f" by {r['by']}" if r['by'] else ''
    price = f"❌ {E(r['price'])}\n✅ {E(r['code'])} with code PADEL10"
    if game == 'quiz':
        L = '\n'.join(f"{'①②③'[i]} {q['label']}: {q['ans']}" for i, q in enumerate(quiz))
        return f"DO YOU REALLY KNOW THIS RACKET? 🎾\n\n3 questions: level, shape and what it's made for. Then the price.\n\n.\n.\n.\n\n🎾 {r['title']}{by}\n\n{about(r)}\n\n{L}\n\n{price}\n\n{FOOT}\n\nHow many did you get right? 0, 1, 2 or 3 👇\n\n{end}\n\n{tags(rk)}"
    top = '8 RACKETS AT THE START. WHICH ONE IS YOURS? 🏁' if hora < 18 else '8 RACKETS. 1 WINNER. PICK YOUR NUMBER BEFORE THE START 🏁'
    return f"{top}\n\nWatch until the end to see who crosses the line first.\n\n.\n.\n.\n\n🏆 {r['title']}{by}\n{price}\n\n{FOOT}\n\nWhich number did you pick? 👇\n\n{end}\n\n{tags([r] + [x for x in rk if x is not r])}"
