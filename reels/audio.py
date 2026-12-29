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
    def save(s, path):
        o = np.tanh(s.o * .95); k = int(R*.5); o[-k:] *= np.linspace(1, 0, k); o *= .88 / max(1e-6, np.abs(o).max())
        w = wave.open(path, 'wb'); w.setparams((1, 2, R, 0, 'NONE', '')); w.writeframes((o*32767).astype('<i2').tobytes())
