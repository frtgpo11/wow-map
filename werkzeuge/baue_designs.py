"""Erzeugt die eigenen Kartendesigns aus den Land- und Zonenmasken.

  docs/karten/design_<name>.webp          Übersicht, ganze Azeroth-Fläche in 3006 x 2004
  docs/karten/design_<name>/<s>_<z>.webp  Kacheln in voller Auflösung (S x 1002 x 668), werden beim Zoomen/Drucken nachgeladen
  docs/karten/zonen_kanten.png            Zonengrenzen (Alpha, Übersichtsgröße)

Designs: holz (gelaserte Schichtholzkarte, Stil nach Fotos in referenz/holzkarte), pergament, nacht.
Alle Längen sind in Pixeln bei S=3 angegeben und werden mit f = S/3 skaliert, damit jede Auflösung gleich aussieht.
Die Bilder sind eigene Grafik: Formen aus den Masken, Gravur aus Kantenerkennung der Ingame-Zonenkarten.
Aufruf: python werkzeuge/baue_designs.py [S]   (Standard 8; braucht ~6 GB RAM)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageDraw

Image.MAX_IMAGE_PIXELS = None
HIER = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HIER, '..', 'docs')
S = int(sys.argv[1]) if len(sys.argv) > 1 else 8
f = S / 3
W, H = 1002 * S, 668 * S
UEBERSICHT = (3006, 2004)
KACHELN = S            # Raster KACHELN x KACHELN, jede Kachel 1002 x 668 Pixel
rng = np.random.default_rng(7)


def px(v):
    """Länge bei S=3 → Länge bei S."""
    return v * f


def ungerade(v):
    k = max(1, round(v * f))
    return k if k % 2 else k + 1


def lade_karten():
    s = open(os.path.join(D, 'daten', 'karten.js'), encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


def ohne_text(bild):
    """Zonenbild ohne eingebrannte Beschriftung (zwischengespeichert in daten/abgeleitet/retusche)."""
    ziel = os.path.join(HIER, '..', 'daten', 'abgeleitet', 'retusche', os.path.basename(bild).replace('.webp', '.png'))
    quelle = os.path.join(D, bild)
    if not os.path.exists(ziel) or os.path.getmtime(ziel) < os.path.getmtime(quelle):
        import cv2
        from text_retusche import retusche
        im = cv2.imread(quelle, cv2.IMREAD_UNCHANGED)
        bgr, _ = retusche(np.ascontiguousarray(im[..., :3]), im[..., 3])
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        cv2.imwrite(ziel, np.dstack([bgr, im[..., 3]]))
    return Image.open(ziel).convert('RGBA')


def platziere(bild, rect):
    x, y, w, h = rect
    im = ohne_text(bild)
    im = im.resize((max(1, round(w * S)), max(1, round(h * S))), Image.LANCZOS)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lay.paste(im, (round(x * S), round(y * S)))
    return lay


def morph(bild, k, op):
    """Min-/Max-Filter (Quadrat k x k) separierbar mit numpy – schnell auch bei großen k."""
    a = np.asarray(bild, dtype=np.uint8)
    r = k // 2
    for achse in (0, 1):
        b = a.copy()
        for s in range(1, r + 1):
            op(b, np.roll(a, s, achse), out=b)
            op(b, np.roll(a, -s, achse), out=b)
        a = b
    return Image.fromarray(a)


def minf(bild, k): return morph(bild, k, np.minimum)
def maxf(bild, k): return morph(bild, k, np.maximum)
def blur(bild, r): return bild.filter(ImageFilter.GaussianBlur(px(r)))


def rauschen(skala, streck=(1, 1)):
    """Weiches Wertrauschen 0..1 als float32-Feld (Holzmaserung bei starker Streckung). skala in S=3-Pixeln."""
    kw, kh = max(2, int(W / px(skala) / streck[0])), max(2, int(H / px(skala) / streck[1]))
    a = (rng.random((kh, kw)) * 255).astype('uint8')
    return np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC), dtype=np.float32)[..., None] / 255


def ringe(maske, abstaende, weich=1.5):
    """Konturen im Abstand d um das Land (Blur + Schwelle), von außen nach innen."""
    return [blur(maske, d).point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(px(weich))) for d in abstaende]


def farbe(rgb, alpha=None):
    im = Image.new('RGBA', (W, H), rgb + (255,))
    if alpha is not None:
        im.putalpha(alpha)
    return im


def flaeche(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype('uint8')).convert('RGBA')


def schatten(maske, versatz=(4, 6), radius=6, staerke=0.55):
    sh = ImageChops.offset(maske, round(px(versatz[0])), round(px(versatz[1]))).filter(ImageFilter.GaussianBlur(px(radius)))
    return sh.point(lambda v: int(v * staerke))


def speichere(bild, name):
    rgb = bild.convert('RGB')
    rgb.resize(UEBERSICHT, Image.LANCZOS).save(os.path.join(D, 'karten', f'design_{name}.webp'), 'WEBP', quality=86, method=6)
    ordner = os.path.join(D, 'karten', f'design_{name}')
    os.makedirs(ordner, exist_ok=True)
    for alt in os.listdir(ordner):
        os.remove(os.path.join(ordner, alt))
    kw, kh = W // KACHELN, H // KACHELN
    for z in range(KACHELN):
        for s in range(KACHELN):
            rgb.crop((s * kw, z * kh, (s + 1) * kw, (z + 1) * kh)).save(os.path.join(ordner, f'{s}_{z}.webp'), 'WEBP', quality=82, method=6)
    print('  gespeichert:', name)


def main():
    print(f'S={S}: {W} x {H} Pixel')
    K = lade_karten()
    # --- Landmaske + Zonen-Zuordnung (laufendes Maximum statt Stapel, spart Speicher) ---
    land = Image.new('L', (W, H), 0)
    best = np.zeros((H, W), dtype=np.uint8)
    idx = np.full((H, W), -1, dtype=np.int16)
    mosaik = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, z in enumerate(K['zonen']):
        lay = platziere(z['bild'], z['rect'])
        a = np.asarray(lay.getchannel('A'), dtype=np.uint8)
        neu = a > best
        best[neu] = a[neu]; idx[neu] = i
        mosaik = Image.alpha_composite(mosaik, lay)
        land = ImageChops.lighter(land, lay.getchannel('A'))
    print('  Mosaik fertig')
    # Land = Vereinigung der Zonenformen; Lücken zwischen Zonen schließen, Binnenlöcher füllen, Kante glätten
    land = land.point(lambda v: 255 if v > 150 else 0)
    land = minf(maxf(land, ungerade(15)), ungerade(15))
    meer = land.copy()
    ImageDraw.floodfill(meer, (0, 0), 128)
    land = meer.point(lambda v: 0 if v == 128 else 255)
    land = blur(land, 3).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(px(1.0)))

    # Zonengrenzen: Kante, wo die stärkste Zone wechselt
    idx[best < 90] = -1
    kante = np.zeros((H, W), dtype=bool)
    kante[:, 1:] |= (idx[:, 1:] != idx[:, :-1]) & (idx[:, 1:] >= 0) & (idx[:, :-1] >= 0)
    kante[1:, :] |= (idx[1:, :] != idx[:-1, :]) & (idx[1:, :] >= 0) & (idx[:-1, :] >= 0)
    del idx, best
    kanten = maxf(Image.fromarray((kante * 255).astype('uint8')), ungerade(1.0)).filter(ImageFilter.GaussianBlur(px(0.5)))
    del kante
    kanten = ImageChops.multiply(kanten, minf(land, ungerade(9)))
    k_rgba = Image.new('RGBA', (W, H), (0, 0, 0, 0)); k_rgba.putalpha(kanten)
    k_rgba.resize(UEBERSICHT, Image.LANCZOS).save(os.path.join(D, 'karten', 'zonen_kanten.png'), optimize=True)
    del k_rgba
    print('  Kanten fertig')

    # Gravur: dunkle Striche der Ingame-Zonenkarten (Berge, Flüsse, Wege) per Hochpass
    grau = mosaik.convert('L')
    hoch = ImageChops.subtract(blur(grau, 3), grau)
    gravur = hoch.point(lambda v: min(255, max(0, (v - 9) * 9)))
    gravur = ImageChops.multiply(gravur, minf(mosaik.getchannel('A').point(lambda v: 255 if v > 250 else 0), ungerade(11)))
    gravur = ImageChops.multiply(gravur, land).filter(ImageFilter.GaussianBlur(px(0.25)))
    del mosaik, grau, hoch
    ufer = ImageChops.subtract(land, minf(land, ungerade(5))).filter(ImageFilter.GaussianBlur(px(0.8)))
    print('  Gravur fertig')

    fein = rauschen(4, (8, 1))
    # --- Design Holz -----------------------------------------------------------
    mas = rauschen(40, (6, 1))
    bild = flaeche(np.array((28, 104, 124), dtype=np.float32) * (0.82 + 0.25 * mas + 0.08 * fein))
    # Tiefenschichten: hellere, erhöhte Platten zum Land hin, jede mit Schattenkante
    stufen = [(90, (24, 88, 108)), (60, (32, 112, 132)), (38, (44, 132, 150)), (20, (62, 152, 166)), (8, (88, 170, 178))]
    for (d, rgb), ring in zip(stufen, ringe(land, [d for d, _ in stufen])):
        platte = flaeche(np.array(rgb, dtype=np.float32) * (0.85 + 0.22 * mas + 0.07 * fein))
        platte.putalpha(ring)
        bild = Image.alpha_composite(bild, farbe((5, 30, 38), alpha=schatten(ring, (3, 4), 4, 0.6)))
        bild = Image.alpha_composite(bild, platte)
    del mas
    # Land: Birkenholz mit Maserung, hoher Schatten
    land_rgba = flaeche(np.array((226, 206, 170), dtype=np.float32) * (0.9 + 0.12 * rauschen(30, (10, 1)) + 0.06 * fein))
    land_rgba.putalpha(land)
    bild = Image.alpha_composite(bild, farbe((10, 25, 30), alpha=schatten(land, (6, 9), 7, 0.75)))
    bild = Image.alpha_composite(bild, land_rgba)
    del land_rgba
    bild = Image.alpha_composite(bild, farbe((92, 58, 30), alpha=gravur.point(lambda v: int(v * 0.85))))
    bild = Image.alpha_composite(bild, farbe((70, 42, 22), alpha=kanten.point(lambda v: int(v * 0.9))))
    bild = Image.alpha_composite(bild, farbe((60, 36, 18), alpha=ufer))   # Brandkante am Ufer (Laser)
    speichere(bild, 'holz')

    # --- Design Pergament ---------------------------------------------------------
    flecken = rauschen(120)
    bild = flaeche(np.array((232, 214, 172), dtype=np.float32) * (0.84 + 0.2 * flecken + 0.05 * fein))
    for d, a in ((40, 60), (24, 80), (12, 110)):
        r = ringe(land, [d], 0.6)[0]
        linie = ImageChops.subtract(r, minf(r, ungerade(3)))
        bild = Image.alpha_composite(bild, farbe((90, 70, 45), alpha=linie.point(lambda v: v * a // 255)))
    bild = Image.alpha_composite(bild, farbe((214, 190, 140), alpha=land))
    bild = Image.alpha_composite(bild, farbe((80, 50, 25), alpha=gravur.point(lambda v: int(v * 0.7))))
    bild = Image.alpha_composite(bild, farbe((120, 30, 25), alpha=kanten.point(lambda v: int(v * 0.55))))
    bild = Image.alpha_composite(bild, farbe((70, 45, 20), alpha=ufer))
    rand = Image.new('L', (W, H), 255)
    b = round(px(40)); rand.paste(0, (b, b, W - b, H - b))
    bild = Image.alpha_composite(bild, farbe((90, 60, 25), alpha=blur(rand, 60).point(lambda v: int(v * 0.7))))
    speichere(bild, 'pergament')

    # --- Design Nacht ---------------------------------------------------------------
    bild = flaeche(np.array((14, 20, 30), dtype=np.float32) * (0.9 + 0.15 * flecken))
    bild = Image.alpha_composite(bild, farbe((40, 90, 120), alpha=blur(land, 14).point(lambda v: v // 3)))
    bild = Image.alpha_composite(bild, farbe((34, 42, 52), alpha=land))
    bild = Image.alpha_composite(bild, farbe((150, 165, 180), alpha=gravur.point(lambda v: int(v * 0.35))))
    bild = Image.alpha_composite(bild, farbe((201, 168, 90), alpha=kanten.point(lambda v: int(v * 0.8))))
    bild = Image.alpha_composite(bild, farbe((120, 170, 200), alpha=ufer))
    speichere(bild, 'nacht')
    print('fertig')


if __name__ == '__main__':
    main()
