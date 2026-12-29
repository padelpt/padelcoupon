"""Gera um reel: python reels/build.py price|arena|race [--date 2026-12-30] [--ids 1,2,3] [--test]
Resultado em reels/out/<data>-<jogo>.mp4 + .json (descrição, ids e preços)."""
import argparse, datetime, json, os, random, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import audio, captions, cutout, names, picks
from playwright.sync_api import sync_playwright
P = lambda *a: os.path.join(HERE, *a)
CHROME = next((c for c in (os.environ.get('CHROME'), '/usr/bin/google-chrome', '/usr/bin/chromium') if c and os.path.exists(c)), None)


def price_quiz(rk, rnd):
    q = []
    for r in rk:
        p = r['price']; end = p - int(p); c = set()
        while len(c) < 2:
            v = round(p * (1 + rnd.choice((-1, 1)) * rnd.uniform(.22, .48)) / 5) * 5 - (5 - 4 - end if end else 0)
            if v > 30 and all(abs(v - x) > p * .15 for x in [p, *c]): c.add(round(v, 2))
        o = [p, *c]; rnd.shuffle(o); q.append(dict(opts=o, ok=o.index(p)))
    return q


def main():
    a = argparse.ArgumentParser(); a.add_argument('game', choices=['price', 'arena', 'race']); a.add_argument('--date', default=datetime.date.today().isoformat()); a.add_argument('--ids'); a.add_argument('--theme'); a.add_argument('--catalog', default=os.path.join(ROOT, 'site')); a.add_argument('--test', action='store_true'); o = a.parse_args()
    day = datetime.date.fromisoformat(o.date); rnd = random.Random(f'{o.date}-{o.game}')
    w = P('work', f'{o.date}-{o.game}'); shutil.rmtree(w, ignore_errors=True); os.makedirs(w); os.makedirs(P('out'), exist_ok=True)
    cat = json.load(open(os.path.join(o.catalog, 'catalog.json'), encoding='utf-8'))
    theme, rk = picks.choose(cat['rackets'], o.game, day, rnd, o.catalog, w, ids=[int(x) for x in o.ids.split(',')] if o.ids else None, theme=o.theme)
    rk = [dict(names.clean(r), id=r['id'], price=r['price'], code=r['priceCode'], year=r['year']) for r in rk]
    D = dict(rackets=rk, theme=theme, date=f"{day.day} {day:%b} {day.year}"); win = None
    if o.game == 'price': D['quiz'] = price_quiz(rk, rnd)
    elif o.game == 'arena':
        import arena_sim; D['sim'] = arena_sim.best(rnd.randrange(10 ** 6)); win = D['sim']['win']
    else:
        import race_sim; D['sim'] = race_sim.best(rnd.randrange(10 ** 6), day); win = D['sim']['win']
    open(os.path.join(w, 'data.js'), 'w').write('const D=' + json.dumps(D) + ';')
    for f in (f'{o.game}.html', 'common.js'): shutil.copy(P(f), w)
    shutil.copytree(P('fonts'), os.path.join(w, 'fonts'))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME); g = b.new_page(viewport=dict(width=1080, height=1920)); g.goto('file://' + os.path.join(w, f'{o.game}.html')); g.evaluate('ready()'); M = g.evaluate('M')
        if o.test:
            for i in range(10): g.evaluate(f'render({.3 + i * (M["END"] - .8) / 9},false)'); g.screenshot(path=os.path.join(w, f't{i}.png'))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(w, 't%d.png'), '-vf', 'scale=432:-1,tile=5x2', '-frames:v', '1', P('out', f'{o.date}-{o.game}.jpg')], check=True); print(json.dumps(M), theme, [r['name'] for r in rk]); return
        n = int(M['END'] * 30); v = os.path.join(w, 'v.mp4')
        f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', v], stdin=subprocess.PIPE)
        for i in range(n): g.evaluate(f'render({i / 30},true)'); f.stdin.write(g.screenshot(type='jpeg', quality=92))
        f.stdin.close(); assert f.wait() == 0; b.close()
    m = audio.Mix(n / 30, rnd.randrange(999)); wav = os.path.join(w, 'a.wav')
    if o.game == 'price':
        m.beat(.0, M['END'] - .4, 118, g=.75)
        for i in range(3):
            t = M['R0'] + i * M['RD']
            for k in range(6): m.add(t + .75 + k * .5, m.mar(76 if k % 2 else 72, .2), .16 + .03 * k)
            m.add(t + 3.75, m.mar(79, .8), .5); m.add(t + 3.85, m.mar(84, .8), .5)
        m.fanfare(M['END'] - 5.1)
    elif o.game == 'arena':
        m.count(); m.beat(M['T0'], M['CARD'] - 1.3, 132); last = -1
        for t, imp, r in D['sim']['ev']:
            if t - last > .05: last = t; m.add(M['T0'] + t, m.mar([60, 62, 64, 67, 69, 72, 74, 76][r], .3), .12 + .3 * min(1, imp / 700)); m.add(M['T0'] + t, m.kick(), .15)
        for t in D['sim']['out']:
            if t: m.add(M['T0'] + t, m.pop(), .5)
        m.add(M['CARD'] - 1.3, m.crowd(), .5); m.fanfare(M['CARD']); m.beat(M['CARD'] + .45, M['END'] - .4, 132, (48, 48, 43, 43), .8)
    else: race_sim.sound(m, M, D['sim'])
    m.save(wav); base = P('out', f'{o.date}-{o.game}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', base + '.mp4'], check=True)
    json.dump(dict(game=o.game, date=o.date, theme=theme, win=win, rackets=rk, caption=captions.make(o.game, theme, rk, win, D['date'])), open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    shutil.rmtree(w); print(base + '.mp4')


if __name__ == '__main__': main()
