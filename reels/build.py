"""Gera um reel: python reels/build.py quiz|race [--date 2026-12-30] [--hora 14] [--ids 1,2,3] [--test]
Resultado em reels/out/<data>-<hora>-<jogo>.mp4 + .json (descrição, ids e preços)."""
import argparse, datetime, json, os, random, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import audio, captions, cutout, names, picks
from playwright.sync_api import sync_playwright
P = lambda *a: os.path.join(HERE, *a)
CHROME = next((c for c in (os.environ.get('CHROME'), '/usr/bin/google-chrome', '/usr/bin/chromium') if c and os.path.exists(c)), None)


def quiz(r):
    """Três perguntas sobre a raquete, com as opções sempre pela mesma ordem."""
    f = lambda q, label, kind, vals, certas, show=None: dict(q=q, label=label, kind=kind, opts=[(show or {}).get(x, x) for x in vals], ok=[vals.index(v) for v in certas])
    q = [f('Who is it for?', 'Level', 'level', picks.NIVEIS, picks.niveis(r)),
         f('What shape is it?', 'Shape', 'shape', ['Round', 'Teardrop', 'Diamond'], [r['shape']]),
         f('What is it made for?', 'Made for', 'style', ['Control', 'All-round', 'Power'], [r['style']], {'All-round': 'Hybrid', 'Power': 'Attack'})]
    for x in q:
        x['ans'] = 'All levels' if len(x['ok']) == 3 else ' + '.join(x['opts'][i] for i in x['ok'])
    q[0]['ans'] = {'Intermediate + Advanced': 'Intermediate and up', 'Beginner + Intermediate': 'Up to intermediate'}.get(q[0]['ans'], q[0]['ans'])
    q[0]['hint'] = 'More than one answer can be right'
    return q


def main():
    a = argparse.ArgumentParser(); a.add_argument('game', choices=['quiz', 'race']); a.add_argument('--hora', type=int, default=20); a.add_argument('--date', default=datetime.date.today().isoformat()); a.add_argument('--musica', default='lofi', choices=['lofi', 'latina']); a.add_argument('--ids'); a.add_argument('--theme'); a.add_argument('--catalog', default=os.path.join(ROOT, 'site')); a.add_argument('--test', action='store_true'); a.add_argument('--capa', action='store_true', help='só as capas, com e sem texto'); o = a.parse_args()
    day = datetime.date.fromisoformat(o.date); rnd = random.Random(f'{o.date}-{o.hora}-{o.game}'); nome = f'{o.date}-{o.hora:02d}-{o.game}'
    w = P('work', nome); shutil.rmtree(w, ignore_errors=True); os.makedirs(w); os.makedirs(P('out'), exist_ok=True)
    cat = json.load(open(os.path.join(o.catalog, 'catalog.json'), encoding='utf-8'))
    theme, raw = picks.choose(cat['rackets'], o.game, day, o.hora, rnd, o.catalog, w, ids=[int(x) for x in o.ids.split(',')] if o.ids else None, theme=o.theme)
    rk = [dict(names.clean(r), id=r['id'], price=r['price'], code=r['priceCode'], year=r['year'], spec={x: r.get(x) for x in ('shape', 'feel', 'faces', 'facesK', 'weightMin', 'weightMax')}) for r in raw]
    D = dict(rackets=rk, theme=theme, date=f"{day.day} {day:%b} {day.year}"); win = None
    if o.game == 'quiz': D.update(quiz=quiz(raw[0]), colors=(PAL := [('#5a2be2', '#5024cf'), ('#0b8079', '#09716b'), ('#1d5fd1', '#1954bb'), ('#c93a72', '#b53266')])[day.toordinal() % 4:] + PAL[:day.toordinal() % 4]); win = 0
    else:
        import race_sim; D['sim'] = race_sim.best(rnd.randrange(10 ** 6), day.toordinal() * 3 + (o.hora - 2) // 6); win = D['sim']['win']
    open(os.path.join(w, 'data.js'), 'w').write('const D=' + json.dumps(D) + ';')
    for f in (f'{o.game}.html', 'common.js'): shutil.copy(P(f), w)
    shutil.copytree(P('fonts'), os.path.join(w, 'fonts'))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME); g = b.new_page(viewport=dict(width=1080, height=1920)); g.goto('file://' + os.path.join(w, f'{o.game}.html')); g.evaluate('ready()'); M = g.evaluate('M')
        for sfx, limpa in (('capa', 'false'), *((('capa-sem-texto', 'true'),) if o.capa else ())): g.evaluate(f'cover({limpa})'); g.screenshot(path=P('out', f'{nome}-{sfx}.png'))
        if o.capa: b.close(); return
        if o.test:
            for i in range(10): g.evaluate(f'render({.3 + i * (M["END"] - .8) / 9},false)'); g.screenshot(path=os.path.join(w, f't{i}.png'))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(w, 't%d.png'), '-vf', 'scale=432:-1,tile=5x2', '-frames:v', '1', P('out', nome + '.jpg')], check=True); print(json.dumps(M), theme, [r['name'] for r in rk]); return
        n = int(M['END'] * 30); v = os.path.join(w, 'v.mp4')
        f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', v], stdin=subprocess.PIPE)
        for i in range(n): g.evaluate(f'render({i / 30},true)'); f.stdin.write(g.screenshot(type='jpeg', quality=92))
        g.evaluate('cover(false)'); capa = g.screenshot(type='jpeg', quality=92)  # a capa fica nos últimos 3 fotogramas, para o Instagram a poder usar
        for _ in range(3): f.stdin.write(capa)
        f.stdin.close(); assert f.wait() == 0; b.close()
    capa_ms = round((n + 1.5) * 1000 / 30); m = audio.Mix((n + 3) / 30, rnd.randrange(999)); wav = os.path.join(w, 'a.wav')
    if o.game == 'quiz':
        getattr(m, o.musica)(0, M['END'] - .3)
        for i in range(3):
            t = M['T0'] + i * M['QD']
            for x in range(3): m.add(t + .4 + x, m.tick(), .30 + .06 * x)
            if i: m.add(t, m.whoosh(), .22)
            for x, n in ((0, 76), (.09, 83)): m.add(t + M['REV'] + x, m.bell(n), .34)
        m.add(M['P0'], m.whoosh(), .3)
        for x in (2.1, 2.3): m.add(M['P0'] + x, m.snare(), .7)
        for x, n in enumerate((72, 76, 79, 84)): m.add(M['P0'] + 2.85 + x * .08, m.bell(n), .3)
    else: race_sim.sound(m, M, D['sim'])
    m.save(wav); base = P('out', nome)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', base + '.mp4'], check=True)
    json.dump(dict(capa_ms=capa_ms, game=o.game, date=o.date, theme=theme, win=win, rackets=rk, caption=captions.make(o.game, theme, rk, win, D['date'], o.hora, D.get('quiz'))), open(base + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    shutil.rmtree(w); print(base + '.mp4')


if __name__ == '__main__': main()
