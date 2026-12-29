"""Descrições: nunca começam pela vencedora, sem piadas; modelo e preços depois dos pontos."""
import re
E = lambda p: f'€{p:.2f}'
FOOT = '🔒 PADEL10 is exclusive to PadelPROShop: 10% off, link in bio'


def tags(rk):
    t = ['padel', 'padelracket', 'padellovers'] + [re.sub(r'\W', '', r['name'].split()[0].lower()) for r in rk[:2]]
    return ' '.join('#' + x for x in dict.fromkeys(t))


def make(game, theme, rk, win, date, hora=20, quiz=None):
    end = f'Partner code. Price checked {date}.'; r = rk[win]; by = f" by {r['by']}" if r['by'] else ''
    price = f"❌ {E(r['price'])}\n✅ {E(r['code'])} with code PADEL10"
    if game == 'quiz':
        L = '\n'.join(f"{'①②③'[i]} {q['label']}: {q['opts'][q['ok']]}" for i, q in enumerate(quiz))
        return f"DO YOU REALLY KNOW THIS RACKET? 🎾\n\n3 questions: level, shape and what it's made for. Then the price.\n\n.\n.\n.\n\n{r['title']}{by}\n{L}\n\n{price}\n\n{FOOT}\n\nHow many did you get right? 0, 1, 2 or 3 👇\n\n{end}\n\n{tags(rk)}"
    top = '8 RACKETS AT THE START. WHICH ONE IS YOURS? 🏁' if hora < 18 else '8 RACKETS. 1 WINNER. PICK YOUR NUMBER BEFORE THE START 🏁'
    return f"{top}\n\nWatch until the end to see who crosses the line first.\n\n.\n.\n.\n\n🏆 {r['title']}{by}\n{price}\n\n{FOOT}\n\nWhich number did you pick? 👇\n\n{end}\n\n{tags([r] + [x for x in rk if x is not r])}"
