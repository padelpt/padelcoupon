"""Som original gerado por código (sem direitos de terceiros)."""
import wave
import numpy as np
R = 44100
tt = lambda s: np.arange(int(R * s)) / R
f = lambda n: 440 * 2 ** ((n - 69) / 12)


class Mix:
    def __init__(s, dur, seed=1): s.n = int(dur * R); s.o = np.zeros(s.n); s.rg = np.random.default_rng(seed)
    def add(s, t, x, g):
        i = int(t * R)
        if 0 <= i < s.n: m = min(len(x), s.n - i); s.o[i:i + m] += x[:m] * g
    def mar(s, n, l=.35): t = tt(l); return (np.sin(2*np.pi*f(n)*t) + .35*np.sin(8*np.pi*f(n)*t)*np.exp(-t*30)) * np.exp(-t*11) * np.minimum(1, t*600)
    def kick(s): t = tt(.25); return np.sin(2*np.pi*(50*t + 8*(1-np.exp(-t*30)))) * np.exp(-t*14)
    def hat(s): t = tt(.07); return np.diff(s.rg.normal(size=len(t)+1)) * np.exp(-t*80)
    def bass(s, n): t = tt(.24); return (np.sin(2*np.pi*f(n)*t) + .4*np.sin(4*np.pi*f(n)*t)) * np.exp(-t*8) * np.minimum(1, t*200)
    def pop(s): t = tt(.35); return np.sin(2*np.pi*(520*t - 560*t*t)) * np.exp(-t*7) * np.minimum(1, t*200)
    def crowd(s): t = tt(1.8); return np.convolve(s.rg.normal(size=len(t)), np.ones(9)/9, 'same') * np.minimum(1, t*5) * np.exp(-t*1.4)
    def beat(s, a, b, bpm=128, ch=(45, 45, 41, 43), g=1):
        B = 60 / bpm; t = a; i = 0
        while t < b - .1:
            s.add(t, s.kick(), .5*g); s.add(t+B/2, s.hat(), .08*g); s.add(t+B/2, s.bass(ch[(i//8) % 4]), .28*g); s.add(t+B*.75, s.bass(ch[(i//8) % 4]+12), .13*g); t += B; i += 1
    def count(s, t0=1.3):
        for i in range(3): s.add(t0 + i*.7, s.mar(69, .4), .5)
        s.add(t0 + 2.1, s.mar(81, .8), .6)
    def fanfare(s, t):
        for i, n in enumerate((72, 76, 79, 84, 88)): s.add(t + i*.09, s.mar(n, .9), .42)
    def snare(s): t = tt(.2); return (.7*s.rg.normal(size=len(t))*np.exp(-t*26) + .6*np.sin(2*np.pi*190*t)*np.exp(-t*30))
    def rim(s): t = tt(.06); return np.sin(2*np.pi*820*t)*np.exp(-t*70) + .3*s.rg.normal(size=len(t))*np.exp(-t*90)
    def tick(s): t = tt(.05); return np.sin(2*np.pi*1500*t)*np.exp(-t*90)
    def bell(s, n): t = tt(1.1); return (np.sin(2*np.pi*f(n)*t) + .3*np.sin(2*np.pi*f(n)*2.76*t)*np.exp(-t*7))*np.exp(-t*4.5)*np.minimum(1, t*400)
    def whoosh(s): t = tt(.45); x = np.convolve(s.rg.normal(size=len(t)), np.ones(14)/14, 'same'); return x*np.sin(np.pi*t/.45)**2*2.2
    def soft(s): t = tt(.05); return np.convolve(s.rg.normal(size=len(t)), np.ones(3)/3, 'same')*np.exp(-t*75)
    def keys(s, n, d):  # piano elétrico suave
        t = tt(d); w = 2*np.pi*f(n)*t; return np.sin(w + .9*np.exp(-t*5)*np.sin(w*2))*np.exp(-t*1.7)*np.minimum(1, t*90)*(1 + .12*np.sin(2*np.pi*4.6*t))*np.minimum(1, (d - t)*14)
    def sub(s, n, d): t = tt(d); w = 2*np.pi*f(n)*t; return (np.sin(w) + .25*np.sin(2*w))*np.minimum(1, t*120)*np.minimum(1, (d - t)*20)*np.exp(-t*1.6)
    def pluck(s, n): t = tt(.42); w = 2*np.pi*f(n)*t; return (np.sin(w) + .5*np.sin(2*w)*np.exp(-t*10) + .25*np.sin(3*w)*np.exp(-t*18))*np.exp(-t*8.5)*np.minimum(1, t*500)
    def lofi(s, a, b):
        """Groove calmo com piano elétrico, a 88 bpm."""
        B = 60/88; bars = [((53, 57, 60, 64), 41), ((52, 55, 59, 62), 40), ((50, 53, 57, 60), 38), ((48, 52, 55, 59), 36)]; t = a; i = 0
        while t < b:
            ch, r = bars[i % 4]
            for q, d in ((0, 1.6), (2.5, 1.3)):
                for j, n in enumerate(ch): s.add(t + q*B + j*.012, s.keys(n + 12, d*B), .085)
            for q, n, d in ((0, r, 1.3), (1.5, r, .45), (2.5, r + 7, .9)): s.add(t + q*B, s.sub(n, d*B), .30)
            for q in (0, 1.66, 2.5): s.add(t + q*B, s.kick(), .55 if q != 1.66 else .35)
            for q in (1, 3): s.add(t + q*B, s.snare(), .22); s.add(t + q*B, s.rim(), .12)
            for q in range(8): s.add(t + (q/2 + (.1 if q % 2 else 0))*B, s.soft(), .10 if q % 2 else .06)
            for q, n in (((.5, 76), (1.6, 79), (3.1, 74)) if i % 2 == 0 else ((.5, 72), (2.1, 76))): s.add(t + q*B, s.pluck(n), .09)
            t += 4*B; i += 1
    def latina(s, a, b):
        """Ritmo latino com cordas dedilhadas, a 98 bpm."""
        B = 60/98; bars = [((57, 60, 64), 45), ((53, 57, 60), 41), ((48, 52, 55), 36), ((55, 59, 62), 43)]; t = a; i = 0
        while t < b:
            ch, r = bars[i % 4]
            for q in range(4): s.add(t + q*B, s.kick(), .55)
            for q in (.75, 1.5, 2.75, 3.5): s.add(t + q*B, s.snare(), .24); s.add(t + q*B, s.rim(), .14)
            for q in range(16): s.add(t + q*B/4, s.soft(), .07 if q % 4 == 2 else .035)
            for q, d in ((0, .7), (1.5, .4), (2, .7), (3.5, .4)): s.add(t + q*B, s.sub(r, d*B), .32)
            for q, j in ((0, 0), (.5, 1), (.75, 2), (1.5, 1), (2, 2), (2.5, 1), (2.75, 0), (3.5, 2)): s.add(t + q*B, s.pluck(ch[j] + 12), .17)
            for q in (0, 1.5): s.add(t + q*B, s.pluck(ch[2] + 24), .06)
            t += 4*B; i += 1
    def save(s, path):
        o = np.tanh(s.o * .95); k = int(R*.5); o[-k:] *= np.linspace(1, 0, k); o *= .88 / max(1e-6, np.abs(o).max())
        w = wave.open(path, 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((o*32767).astype('<i2').tobytes())
