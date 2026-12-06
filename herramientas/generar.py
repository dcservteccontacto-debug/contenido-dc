"""Genera la imagen de una publicación (1080x1350) a partir de un archivo JSON.

Uso:  python3 herramientas/generar.py publicaciones/AAAA-MM-DD.json imagenes/AAAA-MM-DD-servicio.png

JSON de entrada:
{
  "servicio": "wifi" | "red" | "camaras" | "electricidad" | "equipos" | "domotica" | "cable",
  "etiqueta": "SEÑAL WIFI",                       # pastilla superior (corta, mayúsculas)
  "titulo": ["¿Tu WiFi no llega", "*al dormitorio*?"],   # 2–3 líneas; *texto* va en naranja
  "frase": "No es tu celular: es tu red.",        # una línea bajo el dibujo
  "preguntas": ["¿Se corta?", "¿Va lento?", "¿Zonas sin señal?"],  # 3 preguntas cortas (≤ 22 caracteres)
  "llamado": "Agenda una revisión a domicilio"    # primera línea de la banda naranja
}
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
NAVY = (15, 39, 66); ORANGE = (244, 165, 35); WHITE = (255, 255, 255); RED = (230, 57, 46)
WHATSAPP = '+56 9 3696 0695'
FIRMA = 'Dorian Contreras · Instalador autorizado SEC'
WEB = 'dcserviciotecnico.netlify.app'

def F(size, w=800, cond=True):
    return ImageFont.truetype(os.path.join(HERE, 'fonts', f"barlow{'-condensed' if cond else ''}-latin-{w}-normal.woff"), size)

def ss(w, h, fn, s=3):
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), s); return im.resize((w, h), Image.LANCZOS)

def gradient():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((8, 20, 38)), np.array((19, 46, 76))
    g = np.repeat(top * (1 - y) + bot * y, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H * .42) / (H * .75)) ** 2)
    g = g * (1 - .5 * np.clip(d - .35, 0, 1))[..., None]
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')

def glow(base, x, y, r, color, a=.6):
    g = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([r, r, r * 3, r * 3], fill=color + (int(255 * a),))
    g = g.filter(ImageFilter.GaussianBlur(r * .7))
    arr = np.asarray(base, dtype=np.float32); ga = np.asarray(g, dtype=np.float32)
    x0, y0 = x - r * 2, y - r * 2
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + r * 4), min(H, y0 + r * 4)
    sub = ga[ys - y0:ye - y0, xs - x0:xe - x0]
    arr[ys:ye, xs:xe, :3] = np.clip(arr[ys:ye, xs:xe, :3] + sub[..., :3] * sub[..., 3:4] / 255, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def text_block(lines, size, color=WHITE, w=800):
    font = F(size, w)
    segs = []
    for l in lines:
        parts = l.split('*'); seg = []
        for i, p in enumerate(parts):
            if p: seg.append((p, ORANGE if i % 2 else color))
        segs.append(seg)
    widths = [sum(font.getlength(t) for t, _ in s) for s in segs]
    lh = int(size * 1.06); tw = int(max(widths)) + 40; th = lh * len(segs) + 40
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(segs):
        x = (tw - widths[i]) / 2
        for t, c in s:
            d.text((x, 12 + i * lh), t, font=font, fill=c); x += font.getlength(t)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .7)))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 5)); out.alpha_composite(im); return out

def pill(text, size, fg, bg, padx=26, pady=12, icon=None):
    font = F(size, 700); asc, desc = font.getmetrics(); iw = int(size * 1.05) if icon else 0
    bw, bh = int(font.getlength(text) + padx * 2 + iw), int(asc + desc * .3 + pady * 2)
    im = ss(bw, bh, lambda d, s: d.rounded_rectangle([0, 0, bw * s - 1, bh * s - 1], 20 * s, fill=bg))
    d = ImageDraw.Draw(im)
    if icon:
        sz = int(size * .8)
        ic = ss(sz, sz, lambda dd, s: (dd.ellipse([0, 0, sz * s - 1, sz * s - 1], fill=RED),
                                         dd.line([(sz * s * .32, sz * s * .32), (sz * s * .68, sz * s * .68)], fill=WHITE, width=int(sz * s * .13)),
                                         dd.line([(sz * s * .68, sz * s * .32), (sz * s * .32, sz * s * .68)], fill=WHITE, width=int(sz * s * .13))))
        im.alpha_composite(ic, (padx - 6, bh // 2 - sz // 2))
    d.text((padx + iw - 6, pady - desc * .15), text, font=font, fill=fg)
    return im

# ------------------------------------------------------------------ dibujos por servicio (420x420)
S = 420
def icon(servicio):
    def wifi(d, s):
        c = (S * s / 2, S * s * .70)
        for k, r in enumerate([70, 135, 200]):
            col = ORANGE if k < 2 else (120, 140, 160)
            d.arc([c[0] - r * s, c[1] - r * s, c[0] + r * s, c[1] + r * s], 225, 315, fill=col, width=28 * s)
        d.ellipse([c[0] - 26 * s, c[1] - 26 * s, c[0] + 26 * s, c[1] + 26 * s], fill=ORANGE)
    def red(d, s):
        d.rounded_rectangle([60 * s, 90 * s, 360 * s, 330 * s], 36 * s, fill=(236, 238, 242))
        d.rounded_rectangle([110 * s, 140 * s, 310 * s, 280 * s], 14 * s, fill=(40, 44, 52))
        d.rectangle([170 * s, 250 * s, 250 * s, 290 * s], fill=(40, 44, 52))
        for i in range(8): d.rectangle([(128 + i * 21) * s, 150 * s, (140 + i * 21) * s, 190 * s], fill=(214, 168, 60))
        d.line([(210 * s, 330 * s), (210 * s, 410 * s)], fill=(77, 166, 255), width=26 * s)
    def camaras(d, s):
        d.rounded_rectangle([80 * s, 120 * s, 330 * s, 250 * s], 40 * s, fill=(236, 238, 242))
        d.ellipse([90 * s, 135 * s, 200 * s, 235 * s], fill=(40, 44, 52))
        d.ellipse([118 * s, 160 * s, 172 * s, 210 * s], fill=(77, 166, 255))
        d.ellipse([290 * s, 150 * s, 310 * s, 170 * s], fill=RED)
        d.rectangle([250 * s, 250 * s, 280 * s, 330 * s], fill=(200, 204, 212))
        d.rounded_rectangle([200 * s, 320 * s, 340 * s, 350 * s], 10 * s, fill=(200, 204, 212))
    def electricidad(d, s):
        d.rounded_rectangle([70 * s, 70 * s, 350 * s, 350 * s], 44 * s, fill=(246, 246, 243))
        d.ellipse([125 * s, 125 * s, 295 * s, 295 * s], fill=(214, 219, 226))
        for dx in (-50, 0, 50): d.ellipse([(210 + dx - 16) * s, 194 * s, (210 + dx + 16) * s, 226 * s], fill=(50, 54, 62))
        d.polygon([(300 * s, 20 * s), (230 * s, 160 * s), (285 * s, 160 * s), (240 * s, 290 * s), (360 * s, 120 * s), (300 * s, 120 * s), (345 * s, 20 * s)], fill=ORANGE)
    def equipos(d, s):
        d.rounded_rectangle([50 * s, 80 * s, 370 * s, 290 * s], 20 * s, fill=(40, 44, 52))
        d.rounded_rectangle([66 * s, 96 * s, 354 * s, 274 * s], 10 * s, fill=(77, 166, 255))
        d.rectangle([190 * s, 290 * s, 230 * s, 340 * s], fill=(200, 204, 212))
        d.rounded_rectangle([130 * s, 335 * s, 290 * s, 360 * s], 10 * s, fill=(200, 204, 212))
        cx, cy = 210 * s, 185 * s
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx + math.cos(a) * 30 * s, cy + math.sin(a) * 30 * s), (cx + math.cos(a) * 62 * s, cy + math.sin(a) * 62 * s)], fill=WHITE, width=20 * s)
        d.ellipse([cx - 44 * s, cy - 44 * s, cx + 44 * s, cy + 44 * s], fill=WHITE); d.ellipse([cx - 18 * s, cy - 18 * s, cx + 18 * s, cy + 18 * s], fill=(77, 166, 255))
    def domotica(d, s):
        d.polygon([(210 * s, 40 * s), (380 * s, 190 * s), (40 * s, 190 * s)], fill=ORANGE)
        d.rectangle([80 * s, 180 * s, 340 * s, 380 * s], fill=(236, 238, 242))
        d.rounded_rectangle([170 * s, 270 * s, 250 * s, 380 * s], 8 * s, fill=(40, 44, 52))
        c = (210 * s, 245 * s)
        for r in (34, 62):
            d.arc([c[0] - r * s, c[1] - r * s, c[0] + r * s, c[1] + r * s], 220, 320, fill=(77, 166, 255), width=12 * s)
        d.ellipse([c[0] - 10 * s, c[1] - 10 * s, c[0] + 10 * s, c[1] + 10 * s], fill=(77, 166, 255))
    def cable(d, s):
        pts = [(40, 330), (120, 120), (200, 330), (260, 110), (330, 300), (380, 150)]
        for col, off in [((90, 96, 108), 0), ((50, 54, 62), 26), ((140, 146, 156), 52)]:
            P = [((x + off * .3) * s, (y + off) * s) for x, y in pts]
            d.line(P, fill=col, width=22 * s, joint='curve')
        d.line([(120 * s, 60 * s), (300 * s, 380 * s)], fill=RED, width=30 * s)
        d.line([(300 * s, 60 * s), (120 * s, 380 * s)], fill=RED, width=30 * s)
    fn = dict(wifi=wifi, red=red, camaras=camaras, electricidad=electricidad, equipos=equipos, domotica=domotica, cable=cable)[servicio]
    return ss(S, S, fn)

def badge():
    sz = 120
    return ss(sz, sz, lambda d, s: (d.polygon([(sz * s / 2, 6 * s), ((sz - 6) * s, (sz - 10) * s), (6 * s, (sz - 10) * s)], fill=(255, 196, 0)),
                                    d.rectangle([(sz / 2 - 7) * s, 40 * s, (sz / 2 + 7) * s, 78 * s], fill=(40, 10, 10)),
                                    d.ellipse([(sz / 2 - 8) * s, 86 * s, (sz / 2 + 8) * s, 102 * s], fill=(40, 10, 10))))

def render(spec, out):
    im = gradient()
    def put(spr, x, y, center=True):
        if center: x, y = x - spr.width // 2, y - spr.height // 2
        im.alpha_composite(spr, (int(x), int(y)))
    put(pill(spec['etiqueta'].upper(), 36, (40, 8, 8), (255, 196, 0, 255), padx=28, pady=10), W / 2, 72)
    t = text_block(spec['titulo'], 92 if len(spec['titulo']) < 3 else 80)
    put(t, W / 2, 128 + t.height // 2)
    cy = 128 + t.height + 270
    im = glow(im, W // 2, cy, 260, ORANGE, .35)
    put(icon(spec['servicio']).resize((500, 500), Image.LANCZOS), W / 2, cy)
    put(badge(), W / 2 + 215, cy - 185)
    put(text_block([spec['frase']], 52, (255, 160, 140), 700), W / 2, cy + 300)
    ps = [pill(q, 34, WHITE, (110, 20, 20, 240), icon=True, padx=18, pady=12) for q in spec['preguntas']]
    gap = 12; total = sum(p.width for p in ps) + gap * (len(ps) - 1)
    if total > W - 40:  # si no caben, en dos filas
        row1, row2 = ps[:2], ps[2:]
        for row, yy in ((row1, 1048), (row2, 1110)):
            tw = sum(p.width for p in row) + gap * (len(row) - 1); x = (W - tw) / 2
            for p in row: put(p, x, yy, center=False); x += p.width + gap
        band_y = 1176
    else:
        x = (W - total) / 2
        for p in ps: put(p, x, 1068, center=False); x += p.width + gap
        band_y = 1148
    bh = H - band_y - 24
    put(ss(W - 48, bh, lambda d, s: d.rounded_rectangle([0, 0, (W - 48) * s - 1, bh * s - 1], 30 * s, fill=ORANGE)), 24, band_y, center=False)
    lg = Image.open(os.path.join(HERE, 'logo.png')).convert('RGBA').resize((124, 124), Image.LANCZOS)
    m = Image.new('L', (372, 372), 0); ImageDraw.Draw(m).ellipse([0, 0, 371, 371], fill=255); lg.putalpha(m.resize((124, 124), Image.LANCZOS))
    lgs = min(124, bh - 28); lg = lg.resize((lgs, lgs), Image.LANCZOS)
    put(lg, 48, band_y + (bh - lgs) // 2, center=False)
    d = ImageDraw.Draw(im); x0 = 48 + lgs + 22
    d.text((x0, band_y + 12), spec['llamado'], font=F(40, 800), fill=NAVY)
    d.text((x0, band_y + 56), 'WhatsApp ' + WHATSAPP, font=F(56 if bh > 160 else 50, 900), fill=NAVY)
    d.text((x0, band_y + bh - 40), FIRMA, font=F(24, 600, cond=False), fill=NAVY)
    wf = F(28, 800); d.text((W - 52 - wf.getlength(WEB), band_y + bh - 42), WEB, font=wf, fill=NAVY)
    im.convert('RGB').save(out, quality=92)
    return out

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    print(render(spec, sys.argv[2]))
