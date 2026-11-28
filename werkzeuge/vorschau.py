"""Prüfbild: setzt Azeroth, Kontinente und Zonen wie die Seite zusammen. Aufruf: python vorschau.py <ziel.png> [faktor] [x0 y0 x1 y1 in Azeroth-Pixeln]"""
import json, os, sys
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs')
s = open(os.path.join(D, 'daten', 'karten.js'), encoding='utf-8').read(); K = json.loads(s[s.index('=') + 1:s.rindex(';')])
F = float(sys.argv[2]) if len(sys.argv) > 2 else 4
box = [float(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else [0, 0, 1002, 668]
can = Image.open(os.path.join(D, K['basis']['bild'])).convert('RGBA').resize((round(1002 * F), round(668 * F)))
for e in K['kontinente'] + K['zonen']:
    x, y, w, h = e['rect']
    im = Image.open(os.path.join(D, e['bild'])).convert('RGBA').resize((max(1, round(w * F)), max(1, round(h * F))))
    lay = Image.new('RGBA', can.size); lay.paste(im, (round(x * F), round(y * F))); can = Image.alpha_composite(can, lay)
out = can.crop(tuple(round(v * F) for v in box))
out.thumbnail((2000, 2000)); out.save(sys.argv[1])
