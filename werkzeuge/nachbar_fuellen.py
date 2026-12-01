"""Klont für kleine Flicken (Gravur-Reste, Unschärfe, Rechteck-Kanten) die passendste Nachbarfläche
hinein: 8 Richtungen werden probiert, gewählt wird die mit dem kleinsten Farbunterschied am Rand.
Weicher Rand, keine KI – echte Holzstruktur bleibt erhalten.

Aufruf: python nachbar_fuellen.py QUELLE.jpg ZIEL.jpg x0,y0,x1,y1[@dx,dy] ...  (@dx,dy = Quelle von Hand)
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def flicken(a, box, rand=24, versatz=None):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; H, W = a.shape[:2]
    if versatz:  # Quelle von Hand vorgegeben
        sx, sy = x0 + versatz[0], y0 + versatz[1]
        return a[sy - rand:sy + h + rand, sx - rand:sx + w + rand].copy(), (x0 - rand, y0 - rand)
    # Randring um den Flicken (Ziel) zum Vergleich
    def ring(x, y):
        X0, Y0, X1, Y1 = x - rand, y - rand, x + w + rand, y + h + rand
        if X0 < 0 or Y0 < 0 or X1 > W or Y1 > H: return None
        r = a[Y0:Y1, X0:X1].astype(np.float32).copy(); r[rand:-rand, rand:-rand] = np.nan; return r
    ziel = ring(x0, y0)
    best = None
    for dx, dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
        for f in (1.15, 1.6):
            sx, sy = int(x0 + dx * w * f), int(y0 + dy * h * f)
            q = ring(sx, sy)
            if q is None: continue
            inner = a[sy:sy + h, sx:sx + w].astype(np.float32)
            # Quelle soll selbst ruhig sein (keine Schrift): Rand passt + wenig Kanten innen
            d = np.nanmean((q - ziel) ** 2) + 0.5 * np.mean(np.abs(np.diff(inner, axis=1)))
            if best is None or d < best[0]: best = (d, sx, sy)
    _, sx, sy = best
    return a[sy - rand:sy + h + rand, sx - rand:sx + w + rand].copy(), (x0 - rand, y0 - rand)


if __name__ == "__main__":
    img = Image.open(sys.argv[1]).convert("RGB"); a = np.asarray(img)
    for b in sys.argv[3:]:
        teil_b, _, teil_v = b.partition("@")
        box = tuple(int(v) for v in teil_b.split(","))
        teil, pos = flicken(a, box, versatz=tuple(int(v) for v in teil_v.split(",")) if teil_v else None)
        t = Image.fromarray(teil); m = Image.new("L", t.size, 0)
        ImageDraw.Draw(m).rectangle((12, 12, t.width - 12, t.height - 12), 255)
        img.paste(t, pos, m.filter(ImageFilter.GaussianBlur(9)))
        a = np.asarray(img)
    img.save(sys.argv[2], quality=95); print("geflickt", len(sys.argv) - 3, "->", sys.argv[2])
