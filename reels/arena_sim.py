"""Simula 'Last racket standing': 8 raquetes numa arena que encolhe. Devolve posições a 60 fps."""
import math, random
import pymunk
CX, CY = 540, 1010


def run(seed, n=8):
    rnd = random.Random(seed); sp = pymunk.Space(); sp.damping = .55; sp.iterations = 15
    bs = []; order = list(range(n)); rnd.shuffle(order)  # lugares sorteados
    for i in range(n):
        a = order[i] * 2 * math.pi / n - math.pi / 2
        b = pymunk.Body(1, 2600); b.position = CX + 330 * math.cos(a), CY + 330 * math.sin(a); b.angle = a + math.pi / 2
        ss = [pymunk.Circle(b, 58, (0, -40)), pymunk.Poly(b, [(-9, 8), (9, 8), (9, 98), (-9, 98)], radius=2)]
        for s in ss: s.elasticity = .95; s.friction = .3; s.collision_type = 1; s.rid = i
        sp.add(b, *ss); bs.append(b)
    T = [0.]; ev = []
    def post(arb, space, data):
        if arb.is_first_contact and arb.total_impulse.length > 90: ev.append((T[0], arb.total_impulse.length, arb.shapes[0].rid))
    sp.on_collision(1, 1, post_solve=post)
    nxt = [rnd.uniform(.05, .7) for _ in bs]; out = {}; fr = []; dt = 1 / 240; k = 0; end = None
    while T[0] < 32:
        R = 470 if T[0] < 2.5 else max(150, 470 - (T[0] - 2.5) * 17.5)
        alive = [i for i in range(n) if i not in out]
        for i in alive:
            b = bs[i]; d = pymunk.Vec2d(CX, CY) - b.position
            if d.length > R * .72: b.force = d.normalized() * 420
            if T[0] >= nxt[i] and len(alive) > 1:
                near = sorted((j for j in alive if j != i), key=lambda j: (bs[j].position - b.position).length)[:3]
                v = (bs[rnd.choice(near)].position - b.position).normalized().rotated(rnd.gauss(0, .28))
                b.velocity = b.velocity * .4 + v * rnd.uniform(520, 820); b.angular_velocity += rnd.uniform(-5, 5); nxt[i] = T[0] + rnd.uniform(.7, 1.5)
        sp.step(dt); T[0] += dt; k += 1
        for i in alive:
            if (bs[i].position - (CX, CY)).length > R + 8 and len(out) < n - 1:
                out[i] = round(T[0], 3); sp.remove(*bs[i].shapes)
        if k % 4 == 0: fr.append(dict(R=round(R, 1), b=[[round(b.position.x, 1), round(b.position.y, 1), round(b.angle, 3)] for b in bs]))
        if len(out) == n - 1:
            end = end or T[0]
            if T[0] > end + 1.4: break
    if end is None: return None
    win = next(i for i in range(n) if i not in out)
    return dict(seed=seed, frames=fr, out=[out.get(i) for i in range(n)], win=win, end=end, ev=ev)


def best(base, tries=60):
    """Escolhe só pelo ritmo (nunca por quem ganha)."""
    def bad(r):
        o = sorted(x for x in r['out'] if x is not None); gaps = [b - a for a, b in zip([0] + o, o)]
        return abs(r['end'] - 18) * .5 + max(gaps) + (3 if o[0] < 1.5 else 0) + sum(g < .35 for g in gaps)
    return min((r for r in (run(base + i) for i in range(tries)) if r), key=bad)
