"""Descrições: nunca começam pela vencedora, sem piadas; modelo e preços depois dos pontos."""
import re
E = lambda p: f'€{p:.2f}'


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


def cta(r):
    return f"You can find it at padelproshop.com and get 10% off with the discount code PADEL10.\n\n{E(r['price'])} → {E(r['code'])} with PADEL10\n\n✅ Works across the whole store, sale items included\n🌍 Worldwide shipping"


def make(game, theme, rk, win, date, hora=20, quiz=None):
    """Sem linhas de pontos, sem "partner code" e sem "only at" (pedido do João, 30 dez. 2026)."""
    r = rk[win]; by = f" by {r['by']}" if r['by'] else ''; end = f'Price checked on {date}.'
    if game == 'quiz':
        return f"Get to know the {r['title']}{by} 🎾\n\n{about(r)}\n\n{cta(r)}\n\nHow many questions did you get right?\n\n{end}\n\n{tags(rk)}"
    top = '8 rackets at the start. Which one is yours? 🏁' if hora < 18 else '8 rackets, 1 winner. Pick your number before the start 🏁'
    return f"{top}\n\nWatch until the end to see who crosses the line first.\n\nToday's winner is the {r['title']}{by}. {cta(r)}\n\nWhich number did you pick?\n\n{end}\n\n{tags([r] + [x for x in rk if x is not r])}"
