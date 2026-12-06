"""Música original del reel (13 s): pulso de tensión 0–8,5 s y resolución luminosa en el llamado final.
Se genera una sola vez: python3 herramientas/musica.py  →  herramientas/musica_reel.m4a"""
import numpy as np, wave, os, subprocess
SR = 44100; DUR = 13.0; N = int(SR * DUR)
out = np.zeros((N, 2), np.float32)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def env(n, a, d):
    t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def add(sig, t0, g=1.0, pan=0.0):
    i0 = int(t0 * SR); i1 = min(N, i0 + len(sig)); s = sig[:i1 - i0] * g
    out[i0:i1, 0] += s * (1 - max(0, pan)); out[i0:i1, 1] += s * (1 + min(0, pan))
def tone(m, dur, a=.005, d=.3, harm=(1, .3)):
    n = int(SR * dur); t = np.arange(n) / SR
    return sum(h * np.sin(2 * np.pi * hz(m) * (k + 1) * t) for k, h in enumerate(harm)) * env(n, a, d)
def bell(m, dur=2.0):
    n = int(SR * dur); t = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) * env(n, .002, .9) + .45 * np.sin(2 * np.pi * f * 2.76 * t) * env(n, .002, .3) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * env(n, .001, .12)) * .25
rng = np.random.default_rng(3)
beat = 60 / 104
# tensión: bajo pulsante en La menor + tic agudo
for k in range(int(8.5 / beat)):
    t0 = k * beat
    root = [45, 45, 41, 43][(k // 4) % 4]
    add(tone(root, .45, .004, .18, (1, .5, .2)), t0, .55)
    n = int(.04 * SR); add(rng.normal(0, 1, n) * np.exp(-np.arange(n) / (n / 6)) * .12, t0 + beat / 2, 1, .3)
    if k % 2 == 0: add(tone(69 + [0, 3, 7, 3][(k // 2) % 4], .3, .003, .12, (1, .2)), t0, .12, -.3)
# barrido de subida hacia el llamado
n = int(1.2 * SR); t = np.arange(n) / SR
add(np.sin(2 * np.pi * np.cumsum(200 + 1200 * (t / t[-1]) ** 2) / SR) * (t / t[-1]) ** 2 * .1, 7.3)
# resolución: campanas en Do mayor
for k, m in enumerate([72, 76, 79, 84]): add(bell(m, 3.0), 8.5 + k * .12, .9, (-.3, .3, -.15, .15)[k])
for k in range(8):
    add(bell([76, 79, 81, 79, 84, 83, 79, 76][k], 1.6), 9.3 + k * beat / 2, .55, .25 if k % 2 else -.25)
add(tone(48, 4.0, .02, 1.5, (1, .4)), 8.5, .35)
i0 = int(12.2 * SR); out[i0:] *= np.linspace(1, 0, N - i0)[:, None]
out /= np.abs(out).max() / .85
here = os.path.dirname(os.path.abspath(__file__))
wav = os.path.join(here, 'musica_reel.wav')
with wave.open(wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '160k', os.path.join(here, 'musica_reel.m4a')], check=True)
os.remove(wav); print('ok')
