"""Erzeugt die Grundbilder der eigenen Kartendesigns aus den Land- und Zonenmasken.

  docs/karten/design_holz.webp       gelaserte Schichtholzkarte (Stil nach Fotos in referenz/holzkarte)
  docs/karten/design_pergament.webp  alte Seekarte auf Pergament
  docs/karten/design_nacht.webp      dunkle, schlichte Nachtkarte
  docs/karten/zonen_kanten.png       Zonengrenzen (Alpha), wird von allen Designs genutzt

Alle Bilder decken die Azeroth-Fläche (1002 x 668) im Faktor S ab.
Die Bilder sind eigene Grafik: Formen aus den Masken, Gravur aus Kantenerkennung der Ingame-Zonenkarten.
"""
import json, os
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageOps

HIER = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HIER, '..', 'docs')
S = 3
W, H = 1002 * S, 668 * S
rng = np.random.default_rng(7)


def lade_karten():
    s = open(os.path.join(D, 'daten', 'karten.js'), encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


def platziere(bild, rect, groesse=(W, H), kanal='A'):
    x, y, w, h = rect
    im = Image.open(os.path.join(D, bild)).convert('RGBA')
    im = im.resize((max(1, round(w * S)), max(1, round(h * S))), Image.LANCZOS)
    lay = Image.new('RGBA', groesse, (0, 0, 0, 0))
    lay.paste(im, (round(x * S), round(y * S)))
    return lay


def rauschen(w, h, skala, streck=(1, 1)):
    """Weiches Wertrauschen 0..1 (Holzmaserung bei starker Streckung)."""
    kw, kh = max(2, int(w / skala / streck[0])), max(2, int(h / skala / streck[1]))
    a = (rng.random((kh, kw)) * 255).astype('uint8')
    return Image.fromarray(a).resize((w, h), Image.BICUBIC)


def ringe(maske, abstaende, weich=1.5):
    """Konturen im Abstand d um das Land (Blur + Schwelle), von außen nach innen."""
    out = []
    for d in abstaende:
        b = maske.filter(ImageFilter.GaussianBlur(d))
        out.append(b.point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(weich)))
    return out


def farbe(rgb, groesse=(W, H), alpha=None):
    im = Image.new('RGBA', groesse, rgb + (255,))
    if alpha is not None:
        im.putalpha(alpha)
    return im


def schatten(maske, versatz=(4, 6), radius=6, staerke=0.55):
    sh = ImageChops.offset(maske, *versatz).filter(ImageFilter.GaussianBlur(radius))
    return sh.point(lambda v: int(v * staerke))


def main():
    K = lade_karten()
    # --- Landmaske + Zonen-Zuordnung ------------------------------------------
    land = Image.new('L', (W, H), 0)
    zonen_alpha = []
    mosaik = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for z in K['zonen']:
        lay = platziere(z['bild'], z['rect'])
        zonen_alpha.append(np.asarray(lay.getchannel('A'), dtype=np.uint8))
        mosaik = Image.alpha_composite(mosaik, lay)
        land = ImageChops.lighter(land, lay.getchannel('A'))
    # Land = Vereinigung der Zonenformen; kleine Lücken zwischen Zonen schließen, Kante glätten
    land = land.point(lambda v: 255 if v > 150 else 0)
    land = land.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))
    # Binnenlöcher füllen: alles, was vom Rand aus nicht als Meer erreichbar ist, ist Land
    from PIL import ImageDraw
    meer = land.copy()
    ImageDraw.floodfill(meer, (0, 0), 128)
    land = meer.point(lambda v: 0 if v == 128 else 255)
    land = land.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.0))

    # Zonengrenzen: Pixel gehört zur Zone mit höchstem Alpha; Kante, wo der Nachbar anders ist
    stapel = np.stack(zonen_alpha)
    idx = np.argmax(stapel, axis=0).astype(np.int16)
    idx[stapel.max(axis=0) < 90] = -1
    kante = np.zeros_like(idx, dtype=bool)
    kante[:, 1:] |= (idx[:, 1:] != idx[:, :-1]) & (idx[:, 1:] >= 0) & (idx[:, :-1] >= 0)
    kante[1:, :] |= (idx[1:, :] != idx[:-1, :]) & (idx[1:, :] >= 0) & (idx[:-1, :] >= 0)
    kanten = Image.fromarray((kante * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    kanten = ImageChops.multiply(kanten, land.filter(ImageFilter.MinFilter(9)))
    kanten_rgba = Image.new('RGBA', (W, H), (0, 0, 0, 0)); kanten_rgba.putalpha(kanten)
    kanten_rgba.save(os.path.join(D, 'karten', 'zonen_kanten.png'), optimize=True)

    # Gravur: dunkle Striche der Ingame-Zonenkarten (Berge, Flüsse, Wege) per Hochpass
    grau = mosaik.convert('L')
    hoch = ImageChops.subtract(grau.filter(ImageFilter.GaussianBlur(3)), grau)
    gravur = hoch.point(lambda v: min(255, max(0, (v - 9) * 9)))
    gravur = ImageChops.multiply(gravur, mosaik.getchannel('A').point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(11)))
    gravur = ImageChops.multiply(gravur, land)

    # --- Design Holz -----------------------------------------------------------
    holz_meer = Image.new('RGBA', (W, H))
    grund = np.array(Image.new('RGB', (W, H), (28, 104, 124)), dtype=np.float32)
    mas = np.asarray(rauschen(W, H, 40, (6, 1)), dtype=np.float32)[..., None] / 255
    fein = np.asarray(rauschen(W, H, 4, (8, 1)), dtype=np.float32)[..., None] / 255
    grund = grund * (0.82 + 0.25 * mas + 0.08 * fein)
    holz_meer = Image.fromarray(np.clip(grund, 0, 255).astype('uint8')).convert('RGBA')
    # Tiefenschichten: hellere, erhöhte Platten zum Land hin, jede mit Schattenkante
    stufen = [(90, (24, 88, 108)), (60, (32, 112, 132)), (38, (44, 132, 150)), (20, (62, 152, 166)), (8, (88, 170, 178))]
    bild = holz_meer
    for (d, rgb), ring in zip(stufen, ringe(land, [d for d, _ in stufen])):
        textur = np.asarray(bild.convert('RGB'), dtype=np.float32) * 0 + np.array(rgb, dtype=np.float32)
        textur = textur * (0.85 + 0.22 * mas + 0.07 * fein)
        platte = Image.fromarray(np.clip(textur, 0, 255).astype('uint8')).convert('RGBA')
        platte.putalpha(ring)
        bild = Image.alpha_composite(bild, farbe((5, 30, 38), alpha=schatten(ring, (3, 4), 4, 0.6)))
        bild = Image.alpha_composite(bild, platte)
    # Land: Birkenholz mit Maserung, hoher Schatten
    birke = np.array(Image.new('RGB', (W, H), (226, 206, 170)), dtype=np.float32)
    birke = birke * (0.9 + 0.12 * np.asarray(rauschen(W, H, 30, (10, 1)), dtype=np.float32)[..., None] / 255
                     + 0.06 * fein)
    land_rgba = Image.fromarray(np.clip(birke, 0, 255).astype('uint8')).convert('RGBA')
    land_rgba.putalpha(land)
    bild = Image.alpha_composite(bild, farbe((10, 25, 30), alpha=schatten(land, (6, 9), 7, 0.75)))
    bild = Image.alpha_composite(bild, land_rgba)
    bild = Image.alpha_composite(bild, farbe((92, 58, 30), alpha=gravur.point(lambda v: int(v * 0.85))))
    bild = Image.alpha_composite(bild, farbe((70, 42, 22), alpha=kanten.point(lambda v: int(v * 0.9))))
    # Brandkante am Ufer (Laser)
    ufer = ImageChops.subtract(land, land.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(0.8))
    bild = Image.alpha_composite(bild, farbe((60, 36, 18), alpha=ufer))
    bild.convert('RGB').save(os.path.join(D, 'karten', 'design_holz.webp'), 'WEBP', quality=86, method=6)

    # --- Design Pergament ---------------------------------------------------------
    perg = np.array(Image.new('RGB', (W, H), (232, 214, 172)), dtype=np.float32)
    flecken = np.asarray(rauschen(W, H, 120), dtype=np.float32)[..., None] / 255
    perg = perg * (0.84 + 0.2 * flecken + 0.05 * fein)
    bild = Image.fromarray(np.clip(perg, 0, 255).astype('uint8')).convert('RGBA')
    for d, a in ((40, 60), (24, 80), (12, 110)):
        r = ringe(land, [d], 0.6)[0]
        linie = ImageChops.subtract(r, r.filter(ImageFilter.MinFilter(3)))
        bild = Image.alpha_composite(bild, farbe((90, 70, 45), alpha=linie.point(lambda v: v * a // 255)))
    land_p = farbe((214, 190, 140), alpha=land)
    bild = Image.alpha_composite(bild, land_p)
    bild = Image.alpha_composite(bild, farbe((80, 50, 25), alpha=gravur.point(lambda v: int(v * 0.7))))
    bild = Image.alpha_composite(bild, farbe((120, 30, 25), alpha=kanten.point(lambda v: int(v * 0.55))))
    bild = Image.alpha_composite(bild, farbe((70, 45, 20), alpha=ufer))
    rand = Image.new('L', (W, H), 0)
    rand.paste(255, (0, 0, W, H)); rand.paste(0, (40, 40, W - 40, H - 40))
    bild = Image.alpha_composite(bild, farbe((90, 60, 25), alpha=rand.filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.7))))
    bild.convert('RGB').save(os.path.join(D, 'karten', 'design_pergament.webp'), 'WEBP', quality=86, method=6)

    # --- Design Nacht ---------------------------------------------------------------
    nacht = np.array(Image.new('RGB', (W, H), (14, 20, 30)), dtype=np.float32) * (0.9 + 0.15 * flecken)
    bild = Image.fromarray(np.clip(nacht, 0, 255).astype('uint8')).convert('RGBA')
    glow = land.filter(ImageFilter.GaussianBlur(14))
    bild = Image.alpha_composite(bild, farbe((40, 90, 120), alpha=glow.point(lambda v: v // 3)))
    bild = Image.alpha_composite(bild, farbe((34, 42, 52), alpha=land))
    bild = Image.alpha_composite(bild, farbe((150, 165, 180), alpha=gravur.point(lambda v: int(v * 0.35))))
    bild = Image.alpha_composite(bild, farbe((201, 168, 90), alpha=kanten.point(lambda v: int(v * 0.8))))
    bild = Image.alpha_composite(bild, farbe((120, 170, 200), alpha=ufer))
    bild.convert('RGB').save(os.path.join(D, 'karten', 'design_nacht.webp'), 'WEBP', quality=86, method=6)
    print('fertig')


if __name__ == '__main__':
    main()
