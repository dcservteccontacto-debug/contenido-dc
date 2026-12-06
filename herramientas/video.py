"""Genera el reel vertical (1080x1920, 13 s, con música) a partir del mismo JSON de la imagen.

Uso:  python3 herramientas/video.py publicaciones/AAAA-MM-DD.json videos/AAAA-MM-DD-servicio.mp4
      python3 herramientas/video.py publicaciones/AAAA-MM-DD.json imagenes/AAAA-MM-DD-servicio-historia.jpg --historia

Escenas: 0–4 s gancho (etiqueta, título, dibujo, frase) · 4–8,5 s "¿Te pasa esto?" con las 3 preguntas ·
8,5–13 s llamado (logo, llamado, WhatsApp, firma). Usa herramientas/musica_reel.m4a."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import generar as G

W, H, FPS, DUR = 1080, 1920, 30, 13.0
HERE = os.path.dirname(os.path.abspath(__file__))

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, b): return clamp((t - a) / (b - a))

def gradient():
    y = np.linspace(0, 1, H)[:, None, None]
    g = np.repeat(np.array((8, 20, 38)) * (1 - y) + np.array((19, 46, 76)) * y, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H * .45) / (H * .7)) ** 2)
    g = g * (1 - .5 * np.clip(d - .35, 0, 1))[..., None]
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')

def glow_sprite(r, color, a=.5):
    g = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([r, r, r * 3, r * 3], fill=color + (int(255 * a),))
    return g.filter(ImageFilter.GaussianBlur(r * .7))

def paste(base, spr, x, y, a=1.0, s=1.0):
    if spr is None or a <= .01: return
    if abs(s - 1) > .005:
        spr = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.BILINEAR)
    if a < .999:
        spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * a)))
    x0, y0 = int(x - spr.width / 2), int(y - spr.height / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + spr.width), min(H, y0 + spr.height)
    if xe > xs and ye > ys: base.alpha_composite(spr.crop((xs - x0, ys - y0, xe - x0, ye - y0)), (xs, ys))

def build(spec):
    S = {}
    S['bg'] = gradient()
    S['tag'] = G.pill(spec['etiqueta'].upper(), 44, (40, 8, 8), (255, 196, 0, 255), padx=32, pady=12)
    S['title'] = G.text_block(spec['titulo'], 104 if len(spec['titulo']) < 3 else 90)
    S['icon'] = G.icon(spec['servicio']).resize((560, 560), Image.LANCZOS)
    S['badge'] = G.badge().resize((150, 150), Image.LANCZOS)
    S['glow'] = glow_sprite(280, G.ORANGE, .45)
    S['frase'] = G.text_block([spec['frase']], 56, (255, 160, 140), 700)
    S['q_head'] = G.text_block(['¿Te pasa *esto*?'], 110)
    S['qs'] = [G.pill(q, 56, G.WHITE, (110, 20, 20, 240), icon=True, padx=30, pady=22) for q in spec['preguntas']]
    lg = Image.open(os.path.join(HERE, 'logo.png')).convert('RGBA').resize((340, 340), Image.LANCZOS)
    m = Image.new('L', (1020, 1020), 0); ImageDraw.Draw(m).ellipse([0, 0, 1019, 1019], fill=255); lg.putalpha(m.resize((340, 340), Image.LANCZOS))
    S['logo'] = lg; S['logo_glow'] = glow_sprite(220, G.ORANGE, .4)
    S['llamado'] = G.text_block([f"*{spec['llamado']}*"], 70)
    S['wa'] = G.pill('WhatsApp  ' + G.WHATSAPP, 64, G.NAVY, G.ORANGE + (255,), padx=44, pady=26)
    S['nombre'] = G.text_block(['Dorian Contreras'], 72)
    S['sec'] = G.text_block(['Instalador eléctrico autorizado SEC'], 48, (200, 214, 230), 600)
    S['zona'] = G.text_block(['El Monte y alrededores'], 44, (200, 214, 230), 600)
    S['web'] = G.text_block([G.WEB], 54, G.WHITE, 700)
    return S

def frame(S, t):
    im = S['bg'].copy()
    # --- escena 1: gancho (0–4,3 s)
    a1 = 1 - prog(t, 3.9, 4.3)
    if a1 > 0:
        paste(im, S['tag'], W / 2, 300, a1, .85 + .15 * back(prog(t, 0, .4)))
        paste(im, S['title'], W / 2, 300 + 60 + S['title'].height / 2, a1, .94 + .06 * back(prog(t, 0, .5)))
    # dibujo: grande en la escena 1, se achica y sube en la escena 2, se va en la 3
    mv = ease(prog(t, 3.9, 4.6))
    icy = 1000 + (700 - 1000) * mv; isc = (1 - .42 * mv) * (.6 + .4 * back(prog(t, .3, .9)))
    ia = clamp(prog(t, .3, .6)) * (1 - prog(t, 8.2, 8.6))
    pulse = .55 + .25 * math.sin(t * 4)
    paste(im, S['glow'], W / 2, icy, ia * pulse, isc)
    paste(im, S['icon'], W / 2, icy, ia, isc)
    wig = math.sin(t * 18) * 4 * (1 if 1.2 < t < 3.9 else 0)
    paste(im, S['badge'], W / 2 + 250 * isc + wig, icy - 220 * isc, ia * prog(t, 1.1, 1.3), isc * (.7 + .3 * back(prog(t, 1.1, 1.5))))
    if a1 > 0: paste(im, S['frase'], W / 2, 1400, a1 * ease(prog(t, 1.6, 2.1)))
    # --- escena 2: preguntas (4,3–8,6 s)
    a2 = ease(prog(t, 4.2, 4.6)) * (1 - prog(t, 8.2, 8.6))
    if a2 > 0:
        paste(im, S['q_head'], W / 2, 330, a2, .9 + .1 * back(prog(t, 4.2, 4.7)))
        for k, q in enumerate(S['qs']):
            st = 4.8 + k * .8
            paste(im, q, W / 2 + 120 * (1 - ease(prog(t, st, st + .35))), 1060 + k * 165, a2 * ease(prog(t, st, st + .35)))
    # --- escena 3: llamado (8,5–13 s)
    a3 = ease(prog(t, 8.5, 8.9))
    if a3 > 0:
        paste(im, S['logo_glow'], W / 2, 560, a3 * (.6 + .2 * math.sin(t * 3)))
        paste(im, S['logo'], W / 2, 560, a3, .8 + .2 * back(prog(t, 8.5, 9.1)))
        paste(im, S['llamado'], W / 2, 830, ease(prog(t, 9.0, 9.4)))
        beat = .02 * math.sin((t - 10) * 5) if t > 10 else 0
        paste(im, S['wa'], W / 2, 990, ease(prog(t, 9.3, 9.7)), .9 + .1 * back(prog(t, 9.3, 9.8)) + beat)
        paste(im, S['nombre'], W / 2, 1170, ease(prog(t, 9.7, 10.1)))
        paste(im, S['sec'], W / 2, 1245, ease(prog(t, 9.8, 10.2)))
        paste(im, S['web'], W / 2, 1090, ease(prog(t, 9.6, 10.0)))
        paste(im, S['zona'], W / 2, 1305, ease(prog(t, 9.9, 10.3)))
    return im

def render(spec, out):
    S = build(spec); n = int(DUR * FPS)
    tmp = out[:-4] + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', os.path.join(HERE, 'musica_reel.m4a'), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                          '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(S, i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg falló')
    os.replace(tmp, out); return out

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    if len(sys.argv) > 3 and sys.argv[3] == '--historia':  # imagen 1080x1920 del cierre, para la historia de Instagram
        frame(build(spec), 12.0).convert('RGB').save(sys.argv[2], quality=92); print(sys.argv[2])
    elif len(sys.argv) > 3 and sys.argv[3] == '--cuadros':  # revisar 3 cuadros clave como PNG
        S = build(spec)
        for t in (2.5, 7.0, 11.5): frame(S, t).convert('RGB').save(sys.argv[2].replace('.mp4', f'_{t:04.1f}.png'))
    else:
        print(render(spec, sys.argv[2]))
