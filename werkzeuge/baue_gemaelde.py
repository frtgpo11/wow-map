"""Design „Gemälde“: gemalt wirkende Fantasykarte aus dem echten Forever-Gelände.

Grundlage: daten/abgeleitet/gelaende_S<S>.png (werkzeuge/hole_minimap.py + baue_gelaende.py).
Eigene Bildbearbeitung, keine fremde Grafik:
  Meer   – tiefes Nachtblau mit verwirbelten, gemalten Wolkenschlieren, helleres Flachwasser zur Küste
  Land   – Minimap-Gelände malerisch geglättet (kantenerhaltend), kräftigere Farben, Schatten wie erhaben
  Küste  – feine Gischtlinie
  Mahlstrom – prozeduraler Spiralwirbel mit glühendem Kern
Ausgabe wie die anderen Designs: docs/karten/design_gemaelde.webp (Übersicht) + design_gemaelde/<s>_<z>.webp (Kacheln).
Aufruf: python werkzeuge/baue_gemaelde.py [S]   (Standard 8)
"""
import os, sys
import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
D = os.path.join(PROJ, 'docs')
S = int(sys.argv[1]) if len(sys.argv) > 1 else 8
W, H = 1002 * S, 668 * S
f = S / 3                      # Längen unten in Pixeln bei S=3
UEBERSICHT = (3006, 2004)
KACHELN = 8
MAHLSTROM = (500.0, 335.0)     # Kartenmitte zwischen den Kontinenten (Azeroth-Pixel)
rng = np.random.default_rng(11)


def g(r):
    """Gauß-Radius bei S=3 → ungerade Kernbreite bei S (für cv2)."""
    return max(1, r * f)


def blur(a, r):
    return cv2.GaussianBlur(a, (0, 0), g(r))


def rauschen(skala, w=W, h=H):
    """Weiches Wertrauschen 0..1 (float32), skala = Strukturgröße bei S=3."""
    kw, kh = max(2, int(w / (skala * f))), max(2, int(h / (skala * f)))
    return cv2.resize(rng.random((kh, kw), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


def fbm(skala, oktaven=4, w=W, h=H):
    a = np.zeros((h, w), np.float32); amp = 1.0; summe = 0
    for o in range(oktaven):
        a += amp * rauschen(skala / 2 ** o, w, h); summe += amp; amp *= 0.5
    return a / summe


def verwirbeln(feld, staerke, skala):
    """Domain-Warping: Feld entlang zweier Rauschfelder verschieben → gemalte, fließende Schlieren."""
    h, w = feld.shape
    dx = (fbm(skala, 3, w, h) - 0.5) * staerke * f
    dy = (fbm(skala, 3, w, h) - 0.5) * staerke * f
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(feld, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def mische(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a * (1 - t) + b * t


def speichere(rgb, name):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    im.resize(UEBERSICHT, Image.LANCZOS).save(os.path.join(D, 'karten', f'design_{name}.webp'), 'WEBP', quality=86, method=6)
    ordner = os.path.join(D, 'karten', f'design_{name}')
    os.makedirs(ordner, exist_ok=True)
    for alt in os.listdir(ordner):
        os.remove(os.path.join(ordner, alt))
    kw, kh = W // KACHELN, H // KACHELN
    for z in range(KACHELN):
        for s in range(KACHELN):
            im.crop((s * kw, z * kh, (s + 1) * kw, (z + 1) * kh)).save(os.path.join(ordner, f'{s}_{z}.webp'), 'WEBP', quality=82, method=6)
    print('  gespeichert:', name)


def mahlstrom(bild):
    """Spiralwirbel um MAHLSTROM: helle Gischtarme auf dunklem Grund, Sog zur Mitte, roter Glutkern."""
    R = 105 * S
    cx, cy = MAHLSTROM[0] * S, MAHLSTROM[1] * S
    x0, y0, x1, y1 = int(cx - R), int(cy - R), int(cx + R), int(cy + R)
    w, h = x1 - x0, y1 - y0
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32) + x0 - cx, np.arange(h, dtype=np.float32) + y0 - cy)
    r = np.sqrt(gx ** 2 + gy ** 2) / R + 1e-6
    th = np.arctan2(gy, gx)
    phi = th + 2.6 * np.log(r)                      # logarithmische Spirale, wenige weite Windungen
    struktur = fbm(14, 5, w, h)
    arme = 0.5 + 0.5 * np.cos(3 * phi + 5.0 * struktur)
    arme = np.clip(arme * 1.25 - 0.15, 0, 1) ** 1.4
    # feine Schlieren entlang der Strömung: Rauschen in (Spiralwinkel, Radius) abgetastet
    fein = 0.5 + 0.5 * np.cos(22 * phi + 9.0 * fbm(2.5, 3, w, h))
    zer = fbm(4, 4, w, h)
    gischt = arme * (0.45 + 0.55 * fein) * (0.6 + 0.8 * zer)
    gischt = np.clip(gischt * (1.25 - r) * 1.5, 0, 1)
    gischt *= np.clip((1 - r) / 0.55 + (zer - 0.5) * 0.8, 0, 1) ** 1.5 * np.clip((r - 0.05) / 0.15, 0, 1)
    sog = np.clip(1 - r, 0, 1) ** 1.6                # Mitte dunkler (Trichter)
    teil = bild[y0:y1, x0:x1].astype(np.float32)
    teil = mische(teil, teil * 0.35, sog * 0.85)
    teil = mische(teil, np.array([18, 44, 70], np.float32), np.clip(1 - r, 0, 1) ** 0.8 * 0.5)
    teil = mische(teil, np.array([200, 228, 234], np.float32), gischt * 0.92)
    teil = mische(teil, np.array([90, 170, 190], np.float32), np.clip(arme * (1 - r), 0, 1) * 0.25 * (r < 1))
    glut = np.exp(-(r / 0.07) ** 2)
    teil = mische(teil, np.array([255, 120, 40], np.float32), glut * 0.95)
    teil = mische(teil, np.array([255, 230, 160], np.float32), np.exp(-(r / 0.025) ** 2))
    bild[y0:y1, x0:x1] = teil


def main():
    print(f'S={S}: {W} x {H}')
    g8 = cv2.imread(os.path.join(PROJ, 'daten', 'abgeleitet', f'gelaende_S{S}.png'), cv2.IMREAD_UNCHANGED)
    gel = cv2.cvtColor(g8[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32)
    alpha = g8[..., 3]
    # --- Landmaske: Minimap-Wasser ist fast schwarz ------------------------------------------------
    lum = gel.mean(-1)
    land = ((lum > 13) & (alpha > 0)).astype(np.uint8) * 255
    k = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(v * f) | 1, int(v * f) | 1))
    land = cv2.morphologyEx(land, cv2.MORPH_OPEN, k(2))
    land = cv2.morphologyEx(land, cv2.MORPH_CLOSE, k(3))
    land = (blur(land.astype(np.float32), 0.8) > 127).astype(np.float32)
    land_w = blur(land, 0.35)                       # weiche Kante
    print('  Landmaske fertig')

    # --- Meer ----------------------------------------------------------------------------------------
    tief = np.array([9, 24, 44], np.float32); mitte = np.array([18, 52, 82], np.float32)
    flach = np.array([38, 112, 132], np.float32); ganzflach = np.array([70, 160, 168], np.float32)
    wolken = verwirbeln(fbm(110, 5), 260, 140)
    schlieren = verwirbeln(fbm(14, 4), 60, 30)
    meer = mische(tief, mitte, np.clip(wolken * 1.4 - 0.25, 0, 1))
    meer = mische(meer, np.array([28, 70, 104], np.float32), np.clip(schlieren * 1.8 - 1.0, 0, 1) * 0.35)
    # Flachwasser: Abstand zur Küste über gestaffelte Unschärfe
    naehe = np.maximum(blur(land, 22) * 1.6, blur(land, 7) * 1.2)
    naehe = np.clip(naehe, 0, 1)
    meer = mische(meer, flach, np.clip(naehe * 1.3, 0, 1) ** 1.5 * 0.85)
    meer = mische(meer, ganzflach, np.clip(blur(land, 2.5) * 1.6, 0, 1) ** 2 * 0.7)
    korn = (rauschen(1.2) - 0.5) * 10
    meer += korn[..., None]
    del wolken, schlieren, naehe
    print('  Meer fertig')

    # --- Land: malerisch ---------------------------------------------------------------------------
    u8 = np.clip(gel, 0, 255).astype(np.uint8)
    u8 = cv2.bilateralFilter(u8, int(3 * f) | 1, 22, 2 * f)   # leicht malerisch, Geländestruktur bleibt
    lab = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    lab[..., 1] = np.clip(lab[..., 1] * 1.25 + 8, 0, 255)       # Sättigung
    lab[..., 2] = np.clip((lab[..., 2] - 128) * 1.12 + 140, 0, 255)  # Kontrast, etwas heller
    land_rgb = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    # Lokaler Kontrast (Unsharp) für die gemalte Plastik
    land_rgb = np.clip(land_rgb + (land_rgb - blur(land_rgb, 2.5)) * 0.8 + (land_rgb - blur(land_rgb, 0.6)) * 0.5, 0, 255)
    # Pinselstruktur
    pinsel = verwirbeln(fbm(5, 3), 20, 10)
    land_rgb *= (0.92 + 0.16 * pinsel)[..., None]
    # Relief: Höhe grob aus geglätteter Helligkeit, Licht von links oben
    hoehe = blur(land_rgb.mean(-1), 1.2)
    gy_, gx_ = np.gradient(hoehe)
    licht = np.clip(1 + (-gx_ - gy_) * 0.035 / f, 0.72, 1.3)
    land_rgb *= licht[..., None]
    del hoehe, gy_, gx_, licht
    # Kanten-Abdunklung zum Ufer (Klippen) und warmes Licht innen
    innen = blur(land, 4)
    land_rgb = mische(land_rgb * 0.72, land_rgb, np.clip(innen * 1.4, 0, 1))
    del gel, u8, lab, pinsel
    print('  Land fertig')

    # --- Zusammensetzen ----------------------------------------------------------------------------
    schatten = np.roll(np.roll(blur(land, 4), int(3 * f), 0), int(2 * f), 1)
    bild = mische(meer, meer * 0.45, np.clip(schatten * 0.8, 0, 1))
    bild = mische(bild, land_rgb, land_w)
    gischt = np.clip(blur(land, 0.9) - land, 0, 1) * 2.2
    bild = mische(bild, np.array([215, 235, 230], np.float32), np.clip(gischt, 0, 1) * 0.55)
    del meer, land_rgb, schatten
    mahlstrom(bild)
    # Vignette
    yy, xx = np.ogrid[0:H, 0:W]
    vig = ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 1.6
    bild *= np.clip(1.05 - vig, 0.55, 1)[..., None].astype(np.float32)
    speichere(bild, 'gemaelde')
    print('fertig')


if __name__ == '__main__':
    main()
