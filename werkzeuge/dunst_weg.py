"""Nimmt den Dunst aus gefüllten Meeresflächen: Helligkeit und Kontrast der Fläche werden pro Farbkanal
an das umgebende echte Meer angeglichen (Land wird ignoriert), weich ausgeblendet, leicht nachgeschärft.

Aufruf: python dunst_weg.py QUELLE.jpg ZIEL.jpg x0,y0,x1,y1 [...]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RING, WEICH = 220, 70


def angleichen(img, box):
    a = np.asarray(img).astype(np.float32); H, W = a.shape[:2]
    x0, y0, x1, y1 = box
    X0, Y0, X1, Y1 = max(0, x0 - RING), max(0, y0 - RING), min(W, x1 + RING), min(H, y1 + RING)
    teil = a[Y0:Y1, X0:X1]
    meer = teil[..., 0] < teil[..., 2] + 5          # Birkenholz/Wappen ausschließen
    innen = np.zeros(meer.shape, bool); innen[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
    ring, kern = meer & ~innen, meer & innen
    neu = teil.copy()
    for k in range(3):
        mz, sz = teil[..., k][ring].mean(), teil[..., k][ring].std()
        mh, sh = teil[..., k][kern].mean(), teil[..., k][kern].std()
        neu[..., k] = (teil[..., k] - mh) / max(sh, 1) * sz + mz
    m = Image.new("L", (X1 - X0, Y1 - Y0), 0)
    ImageDraw.Draw(m).rectangle((x0 - X0 + WEICH // 2, y0 - Y0 + WEICH // 2, x1 - X0 - WEICH // 2, y1 - Y0 - WEICH // 2), 255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(WEICH / 2)), np.float32)[..., None] / 255
    m = m * meer[..., None]                            # nur Meer verändern
    neu_b = Image.fromarray(neu.clip(0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(3, 60, 2))
    erg = teil * (1 - m) + np.asarray(neu_b, np.float32) * m
    a[Y0:Y1, X0:X1] = erg
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    img = Image.open(sys.argv[1]).convert("RGB")
    for b in sys.argv[3:]:
        img = angleichen(img, tuple(int(v) for v in b.split(",")))
    img.save(sys.argv[2], quality=95); print("entdunstet ->", sys.argv[2])
