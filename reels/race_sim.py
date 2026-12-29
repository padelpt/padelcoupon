"""Corrida: 8 raquetes descem uma pista montada por secções (ordem diferente todos os dias)."""
import json, math, random
import pymunk
V = pymunk.Vec2d; GATE = 1010; COLORS = [('#2467e0', '#1b52ba'), ('#d9622b', '#c25220'), ('#0f8f78', '#0c7a66'), ('#7a3fe0', '#6730c6'), ('#d63f7a', '#bd3068')]


def track(rnd):
    seg, peg, spin, mov = [], [], [], []; y = 1450
    def pegs(y, n=3):
        for r in range(n):
            for c in range(5 if r % 2 else 4): peg.append((60 + c*240 if r % 2 else 180 + c*240, y + r*225, 28))
        return y + n*225 + 250
    def zig(y, n=4):
        for j in range(n): seg.append((30, y, 760, y+190) if j % 2 == 0 else (1050, y, 320, y+190)); y += 380
        return y + 230
    def spins(y):
        spin.extend([(300, y+160, 190, 2.), (780, y+160, 190, -2.), (540, y+580, 200, 2.4), (220, y+940, 150, -2.2), (860, y+940, 150, 2.2)]); return y + 1300
    def movers(y):
        seg.extend([(30, y, 330, y+260), (1050, y, 750, y+260)]); mov.extend([(540, y+580, 150, 300, 1.5), (540, y+930, 150, 300, -1.9)]); return y + 1330
    parts = [zig, spins, movers]; rnd.shuffle(parts); y = pegs(y)
    for i, p in enumerate(parts):
        y = p(y)
        if i == 1: y = pegs(y)
    y = pegs(y); fin = y + 200
    return [(30, 0, 30, fin+1500), (1050, 0, 1050, fin+1500)] + seg, peg, spin, mov, fin


def run(seed, tr, save=False):
    rnd = random.Random(seed); sp = pymunk.Space(); sp.gravity = (0, 1050); sp.iterations = 20; seg, peg, spin, mov, FIN = tr; st = sp.static_body
    def fix(s, e, f): s.elasticity = e; s.friction = f; s.collision_type = 2; sp.add(s)
    for a in seg: fix(pymunk.Segment(st, a[:2], a[2:], 12), .35, .12)
    for x, y, r in peg: fix(pymunk.Circle(st, r, (x, y)), .75, .2)
    sb, mb = [], []
    for x, y, l, w in spin:
        b = pymunk.Body(body_type=pymunk.Body.KINEMATIC); b.position = x, y; b.angular_velocity = w; sp.add(b); sb.append(b)
        for A in ((-l, 0, l, 0), (0, -l, 0, l)): fix(pymunk.Segment(b, A[:2], A[2:], 13), .5, .2)
    for x, y, l, amp, w in mov:
        b = pymunk.Body(body_type=pymunk.Body.KINEMATIC); b.position = x, y; sp.add(b); mb.append((b, amp, w))
        fix(pymunk.Segment(b, (-l, 40), (0, -20), 13), .5, .1); fix(pymunk.Segment(b, (0, -20), (l, 40), 13), .5, .1)
    bs = []
    for i in range(8):
        b = pymunk.Body(1, 2600); b.position = 103 + i*125, 880; b.angle = rnd.uniform(-.02, .02); b.velocity = rnd.uniform(-60, 60), rnd.uniform(0, 60); b.angular_velocity = rnd.uniform(-1.5, 1.5)
        ss = [pymunk.Circle(b, 54, (0, -38)), pymunk.Poly(b, [(-9, 5), (9, 5), (9, 92), (-9, 92)], radius=2)]
        for s in ss: s.elasticity = .45; s.friction = .25; s.collision_type = 1
        sp.add(b, *ss); bs.append(b)
    ev = []; T = 0.; now = [0.]
    def post(arb, space, data):
        if arb.is_first_contact and arb.total_impulse.length > 110: ev.append((now[0], arb.total_impulse.length, arb.shapes[0].body.position.x))
    for q in (1, 2): sp.on_collision(1, q, post_solve=post)
    fr, near, done, leads, ld, k, dt = [], [], {}, 0, None, 0, 1/480
    while T < 34:
        for b, amp, w in mb: b.velocity = amp*w*math.cos(w*T), 0
        my = max(b.position.y for b in bs)
        for b in bs:  # quem vai atrás leva um pequeno impulso
            q = min(1, max(0, my - b.position.y - 150) / 900); b.force = 0, 1155*q; v = b.velocity; mx = 900 + 900*q
            if v.length > mx: b.velocity = v * (mx / v.length)
            if abs(b.angular_velocity) > 9: b.angular_velocity *= .98
        sp.step(dt); T += dt; now[0] = T; k += 1
        for i, b in enumerate(bs):
            if i not in done and b.position.y > FIN: done[i] = T
        if k % 48 == 0 and T > 2: near.append(sum(my - b.position.y < 900 for b in bs))
        if k % 8 == 0:
            if save: fr.append([[round(b.position.x, 1), round(b.position.y, 1), round(b.angle, 3)] for b in bs] + [[round(b.angle, 3) for b in sb], [round(b.position.x, 1) for b, *_ in mb]])
            l = max(range(8), key=lambda i: bs[i].position.y)
            if k % 64 == 0 and l != ld: leads += ld is not None; ld = l
        if done and T > min(done.values()) + 2.2: break
    if not done: return None
    o = sorted(done, key=done.get); w = done[o[0]]
    r = dict(seed=seed, win=o[0], end=w, margin=done[o[1]] - w if len(o) > 1 else 9, leads=leads, near=sum(near)/len(near), low=sum(x < 3 for x in near)/len(near))
    if save: r.update(frames=fr, ev=ev, seg=seg, peg=peg, spin=spin, mov=mov, FIN=FIN)
    return r


def best(base, day, tries=70):
    """Escolhe a corrida só pelo espetáculo (nunca por quem ganha)."""
    tr = track(random.Random(base)); R = [r for r in (run(base + i, tr) for i in range(tries)) if r]
    b = min(R, key=lambda r: r['low']*8 + min(r['margin'], 1.5)*4 - r['leads']*.15 - r['near']*.3 + abs(r['end'] - 21)*.15)
    return dict(run(b['seed'], tr, True), colors=COLORS[day.toordinal() % len(COLORS)])


def sound(m, M, s):
    P = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81]; last = -1; m.count(); m.beat(M['T0'], M['S1'], 132)
    def vt(x):
        a = M['T0'] + x/M['SP']
        if a < M['S1']: return a
        u = M['S1'] + (x - (s['end'] - .42))/.3
        return u if u < M['S2'] else M['S2'] + (x - s['end'] - .2)/.6
    for t, imp, x in s['ev']:
        v = vt(t)
        if v < M['CARD'] and v - last > .055: last = v; m.add(v, m.mar(P[int(min(9, max(0, x/108)))]), .1 + .28*min(1, imp/900))
    for q in (0, .5, 1., 1.42): m.add(M['S1'] + q, m.kick(), .8)
    m.add(M['S1'] + 1.4, m.crowd(), .5); m.fanfare(M['CARD']); m.beat(M['CARD'] + .45, M['END'] - .4, 132, (48, 48, 43, 43), .8)
