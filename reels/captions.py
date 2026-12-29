"""Descrições: nunca começam pela vencedora, sem piadas; modelo e preços depois dos pontos."""
import re
E = lambda p: f'€{p:.2f}'
FOOT = '🔒 PADEL10 is exclusive to PadelPROShop: 10% off, link in bio'


def tags(rk):
    t = ['padel', 'padelracket', 'padellovers'] + [re.sub(r'\W', '', r['name'].split()[0].lower()) for r in rk[:2]]
    return ' '.join('#' + x for x in dict.fromkeys(t))


def make(game, theme, rk, win, date):
    end = f'Partner code. Price checked {date}.'
    if game == 'price':
        L = '\n\n'.join(f"{i + 1}️⃣ {r['title']}\n❌ {E(r['price'])}\n✅ {E(r['code'])} with code PADEL10" for i, r in enumerate(rk))
        return f'CAN YOU GUESS ALL 3 PADELPROSHOP PRICES? 💶\n\nYou have 3 seconds for each racket.\n\n.\n.\n.\n\n{L}\n\n{FOOT}\n\nHow many did you get? 0, 1, 2 or 3 👇\n\n{end}\n\n{tags(rk)}'
    r = rk[win]; by = f" by {r['by']}" if r['by'] else ''
    top = {'arena': f'8 RACKETS. THE ARENA KEEPS SHRINKING. ONLY 1 STAYS IN 🟢\n\nPick your number before the start and watch until the end.', 'race': '8 RACKETS. 1 WINNER. PICK YOUR NUMBER BEFORE THE START 🏁\n\nWatch until the end to see who crosses the line first.'}[game]
    return f"{top}\n\n.\n.\n.\n\n🏆 {r['title']}{by}\n❌ {E(r['price'])}\n✅ {E(r['code'])} with code PADEL10\n\n{FOOT}\n\nWhich number did you pick? 👇\n\n{end}\n\n{tags([r] + [x for x in rk if x is not r])}"
