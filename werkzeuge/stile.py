"""Eigene Kartendesigns in hoher Auflösung, kachelweise aus echten Geländedaten (karte_felder.py).

Aufruf:  python werkzeuge/stile.py <design[,design…]> [S …]      z. B.  python werkzeuge/stile.py holz 8 16
         python werkzeuge/stile.py holz probe <sp> <ze> [S]      (eine Kachel als Probe in den Scratch-Ordner)
Ausgabe: docs/karten/design_<name>/<S>/<sp>_<ze>.webp   (Kacheln 1002 x 668 im Raster S x S)
         docs/karten/design_<name>.webp                  (Übersicht 3006 x 2004, aus Stufe 8)
Alle Muster (Rauschen, Symbole) hängen nur von Azeroth-Koordinaten ab → nahtlos über Kacheln und Stufen.
"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karte_felder import felder, KW, KH, W, H, PROJ

D = os.path.join(PROJ, 'docs', 'karten')
UEBERSICHT = (3006, 2004)


# ---------------------------------------------------------------- Rauschen (deterministisch, global)
def _hash(ix, iy, seed):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 2654435761) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF).astype(np.float32) / 0xFFFFFF


def wertrauschen(x, y, seed=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = (x - ix).astype(np.float32), (y - iy).astype(np.float32)
    ix, iy = ix.astype(np.int64), iy.astype(np.int64)
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * sx) * (1 - sy) + (c + (d - c) * sx) * sy


def fbm(x, y, oktaven=4, seed=0):
    s = np.zeros(x.shape, np.float32); amp, summe = 1.0, 0.0
    for o in range(oktaven):
        s += amp * wertrauschen(x * 2 ** o, y * 2 ** o, seed + o * 17); summe += amp; amp *= 0.5
    return s / summe


# ---------------------------------------------------------------- Hilfen
def mische(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a * (1 - t) + b * t


def linie(abstand, breite):
    """Kantenglatte Linie aus einem Pixelabstandsfeld."""
    return np.clip(breite / 2 + 0.5 - np.abs(abstand), 0, 1)


def kuesten_abstand(land):
    """Vorzeichenbehafteter Abstand (Pixel) zur Küstenlinie land == 0.5, aus der weichen Maske."""
    gy, gx = np.gradient(land)
    return (land - 0.5) / np.maximum(np.hypot(gx, gy), 1e-3)


def relief(F, licht=(-1.0, -1.0), z=1.0):
    gy, gx = np.gradient(F['hoehe'], F['px_m'])
    l = np.array(licht, np.float32); l /= np.linalg.norm(l)
    n = np.dstack([-gx * z, -gy * z, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n[..., 0] * l[0] * 0.7 + n[..., 1] * l[1] * 0.7 + n[..., 2] * 0.7     # ≈ 0.7 flach


def koord(F):
    h, w = F['hoehe'].shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float64) + F['ox'] + 0.5, np.arange(h, dtype=np.float64) + F['oy'] + 0.5)
    return gx / F['S'], gy / F['S']          # Azeroth-Koordinaten


# ---------------------------------------------------------------- Symbole (Berge, Bäume)
def symbole(F, art, zelle, auswahl, seed):
    """Liste (x_px, y_px, größe_az, zufall) für Symbole auf einem globalen Zufallsraster (Zelle in Azeroth-Pixeln).
    auswahl: Feld 0..1 (Wahrscheinlichkeit) im Blockraster."""
    S = F['S']; h, w = auswahl.shape
    x0, y0 = F['ox'] / S, F['oy'] / S; x1, y1 = x0 + w / S, y0 + h / S
    cx = np.arange(math.floor(x0 / zelle) - 1, math.ceil(x1 / zelle) + 1)
    cy = np.arange(math.floor(y0 / zelle) - 1, math.ceil(y1 / zelle) + 1)
    CX, CY = np.meshgrid(cx, cy)
    jx = _hash(CX, CY, seed); jy = _hash(CX, CY, seed + 1); z = _hash(CX, CY, seed + 2); g = _hash(CX, CY, seed + 3)
    zeilenversatz = (CY % 2) * 0.5
    ax = (CX + zeilenversatz + 0.15 + 0.7 * jx) * zelle; ay = (CY + 0.15 + 0.7 * jy) * zelle
    px, py = ax * S - F['ox'], ay * S - F['oy']
    ok = (px >= 0) & (py >= 0) & (px < w) & (py < h)
    px, py, z, g = px[ok], py[ok], z[ok], g[ok]
    p = auswahl[py.astype(int), px.astype(int)]
    nimm = z < p
    erg = list(zip(px[nimm], py[nimm], g[nimm]))
    erg.sort(key=lambda e: e[1])            # hinten (oben) zuerst zeichnen
    return erg


def zeichne_berge(F, liste, groesse_az, farbe_brand=None, farbe_licht=None, ueberabtastung=3):
    """Gravierte Gebirgssymbole: Grat mit Haupt- und Nebengipfel, Lichtseite frei, Schattenseite eingebrannt und schraffiert."""
    S = F['S']; h, w = F['hoehe'].shape; u = ueberabtastung
    brand = Image.new('L', (w * u, h * u), 0); licht = Image.new('L', (w * u, h * u), 0)
    db, dl = ImageDraw.Draw(brand), ImageDraw.Draw(licht)
    for px, py, g in liste:
        s = groesse_az * S * (0.8 + 0.7 * g) * u
        x, y = px * u, py * u
        lw = max(1, round(0.075 * groesse_az * S * u))
        neben = g > 0.35
        hb = s * 0.62
        spitze = (x - s * 0.08 + (g - 0.5) * s * 0.15, y - s * 0.7)
        fuss_l, fuss_r = (x - hb, y + s * 0.28), (x + hb, y + s * 0.28)
        umriss = [fuss_l, spitze]
        if neben:
            sattel = (x + s * 0.2, y - s * 0.22); zweit = (x + s * 0.38, y - s * 0.42)
            umriss += [sattel, zweit, fuss_r]
        else:
            umriss += [fuss_r]
        dl.polygon(umriss, fill=255); db.polygon(umriss, fill=0)
        # Schattenseite: von der Spitze schräg nach unten
        grat = (x + s * 0.02, y + s * 0.28)
        schatten = [spitze] + umriss[2:] + [grat]
        db.polygon(schatten, fill=185)
        for t in np.linspace(0.18, 0.9, 5):
            a_ = (spitze[0] + (umriss[2][0] - spitze[0]) * t, spitze[1] + (umriss[2][1] - spitze[1]) * t)
            b_ = (spitze[0] + (grat[0] - spitze[0]) * t, spitze[1] + (grat[1] - spitze[1]) * t)
            db.line([a_, b_], fill=255, width=max(1, lw // 2))
        db.line(umriss, fill=255, width=lw, joint='curve')
        db.line([spitze, grat], fill=200, width=max(1, lw // 2))
    brand = np.asarray(brand.resize((w, h), Image.LANCZOS), np.float32) / 255
    licht = np.asarray(licht.resize((w, h), Image.LANCZOS), np.float32) / 255
    return brand, licht


def zeichne_baeume(F, liste, groesse_az, ueberabtastung=3):
    S = F['S']; h, w = F['hoehe'].shape; u = ueberabtastung
    brand = Image.new('L', (w * u, h * u), 0); deck = Image.new('L', (w * u, h * u), 0)
    db, dd = ImageDraw.Draw(brand), ImageDraw.Draw(deck)
    for px, py, g in liste:
        s = groesse_az * S * (0.8 + 0.4 * g) * u; x, y = px * u, py * u
        lw = max(1, round(0.08 * groesse_az * S * u))
        pts = [(x, y - s * 0.7), (x - s * 0.32, y - s * 0.15), (x - s * 0.16, y - s * 0.15), (x - s * 0.4, y + s * 0.3),
               (x + s * 0.4, y + s * 0.3), (x + s * 0.16, y - s * 0.15), (x + s * 0.32, y - s * 0.15)]
        dd.polygon(pts, fill=255); db.polygon(pts, fill=0)
        db.line(pts + [pts[0]], fill=255, width=lw, joint='curve')
        db.line([(x, y + s * 0.3), (x, y + s * 0.5)], fill=255, width=lw)
        db.polygon([(x, y - s * 0.7), (x + s * 0.32, y - s * 0.15), (x + s * 0.16, y - s * 0.15), (x + s * 0.4, y + s * 0.3), (x, y + s * 0.3)], fill=190)
    brand = np.asarray(brand.resize((w, h), Image.LANCZOS), np.float32) / 255
    deck = np.asarray(deck.resize((w, h), Image.LANCZOS), np.float32) / 255
    return brand, deck


def gelaende_masken(F):
    """Gebirge (0..1) aus lokaler Reliefenergie und Wald (0..1) aus der Minimap-Farbe."""
    S = F['S']; hoehe = F['hoehe']
    r = max(2, int(3.5 * S))
    mittel = cv2.blur(hoehe, (2 * r + 1, 2 * r + 1)); quad = cv2.blur(hoehe * hoehe, (2 * r + 1, 2 * r + 1))
    energie = np.sqrt(np.maximum(quad - mittel * mittel, 0))                 # Standardabweichung in Metern
    umgebung = cv2.blur(hoehe, (int(12 * S) | 1, int(12 * S) | 1))
    ueber = np.clip((hoehe - umgebung - 5) / 40, 0, 1)                         # deutlich höher als die Umgebung
    berg = np.clip((energie - 26) / 30, 0, 1) * (0.35 + 0.65 * ueber)
    berg = cv2.GaussianBlur(berg, (0, 0), S * 0.8) * (F['land'] > 0.5)
    mini = F['mini'].astype(np.float32)
    hsv = cv2.cvtColor(F['mini'], cv2.COLOR_RGB2HSV).astype(np.float32)
    gruen = ((hsv[..., 0] > 28) & (hsv[..., 0] < 85) & (hsv[..., 1] > 70) & (hsv[..., 2] > 35) & (hsv[..., 2] < 150)).astype(np.float32)
    wald = cv2.GaussianBlur(gruen, (0, 0), max(1, S * 0.8))
    wald = np.clip((wald - 0.45) * 3, 0, 1) * (F['land'] > 0.5) * (1 - berg)
    return berg, wald


# ---------------------------------------------------------------- Design Holz
def holz(F):
    S = F['S']; land = F['land']; ax, ay = koord(F)
    # Maserung (quer verlaufend) für Meer und Land
    maser_gross = fbm(ax * 0.03, ay * 0.9, 4, 3)
    maser_fein = fbm(ax * 0.4, ay * 9.0, 3, 5)
    # --- Meer: gefräste Tiefenstufen um das Land, organische Kanten
    aussen = (land < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(aussen, cv2.DIST_L2, 5) / S                     # Abstand zum Land in Azeroth-Pixeln
    welle = (fbm(ax * 0.09, ay * 0.09, 4, 11) - 0.5) * 9 + (fbm(ax * 0.35, ay * 0.35, 3, 12) - 0.5) * 2.5
    dw = d + welle * np.clip(d / 4, 0, 1)
    stufen = [27, 18, 11.5, 6.5, 3.2]
    farben = [(30, 92, 112), (37, 108, 128), (46, 124, 142), (58, 140, 156), (74, 157, 170), (92, 172, 182)]
    bild = np.zeros(land.shape + (3,), np.float32) + np.array(farben[0], np.float32)
    aa = 1.0 / S
    for i, t in enumerate(stufen):
        platte = np.clip((t - dw) / aa * 0.5 + 0.5, 0, 1)                    # 1 = näher am Land als t
        # Schattenwurf der Plattenkante nach unten rechts
        verschoben = np.roll(np.roll(platte, int(0.5 * S), 0), int(0.35 * S), 1)
        schatten = np.clip(cv2.GaussianBlur(verschoben, (0, 0), 0.35 * S) - platte, 0, 1)
        bild = mische(bild, bild * 0.55, schatten * 0.8)
        bild = mische(bild, np.array(farben[i + 1], np.float32), platte)
        # feine helle Fräskante
        kante = np.clip(1 - np.abs(t - dw) / (0.12 + aa), 0, 1) * 0.25
        bild = mische(bild, np.array((190, 225, 230), np.float32), kante)
    # offenes Meer: frei geformte, leicht erhabene Platten wie ausgesägt
    frei = fbm(ax * 0.035, ay * 0.035, 4, 21) + (fbm(ax * 0.15, ay * 0.15, 2, 22) - 0.5) * 0.1
    for schwelle, farbe_, staerke in ((0.70, farben[1], 0.8),):
        p_ = np.clip((frei - schwelle) / 0.004, 0, 1) * np.clip((dw - 26) / 6, 0, 1)
        vs = np.roll(np.roll(p_, int(0.5 * S), 0), int(0.35 * S), 1)
        bild = mische(bild, bild * 0.55, np.clip(cv2.GaussianBlur(vs, (0, 0), 0.35 * S) - p_, 0, 1) * 0.8)
        bild = mische(bild, np.array(farbe_, np.float32), p_ * staerke)
    bild *= (0.9 + 0.12 * maser_gross + 0.05 * maser_fein)[..., None]
    # --- Land: erhabenes Birkensperrholz
    sd = kuesten_abstand(land)
    land_hart = np.clip(sd + 0.5, 0, 1)
    ls = np.roll(np.roll(land_hart, int(0.7 * S), 0), int(0.5 * S), 1)
    bild = mische(bild, bild * 0.35, np.clip(cv2.GaussianBlur(ls, (0, 0), 0.6 * S) - land_hart, 0, 1) * 0.9)
    birke = np.array((238, 223, 194), np.float32) * (0.92 + 0.08 * maser_gross + 0.05 * maser_fein)[..., None]
    # leichtes Relief, damit Täler/Höhen lesbar bleiben (sehr dezent, Holz bleibt hell)
    bild = mische(bild, birke, land_hart)
    brand = np.array((88, 56, 30), np.float32)
    # Ufer-Brandkante
    bild = mische(bild, brand, linie(sd, max(1.2, 0.28 * S)) * 0.95)
    # Zonengrenzen eingebrannt
    grenze = linie(F['grenze'], max(1.2, 0.22 * S)) * land_hart
    bild = mische(bild, brand, grenze * 0.85)
    # Gebirge und Wälder als Gravur
    berg, wald = gelaende_masken(F)
    b_liste = symbole(F, 'berg', 1.75, np.clip((berg - 0.15) * 1.6, 0, 1), 101)
    t_liste = symbole(F, 'baum', 1.15, np.clip((wald - 0.2) * 1.5, 0, 1) * 0.6, 202)
    bb, bl = zeichne_berge(F, b_liste, 2.3)
    tb, td = zeichne_baeume(F, t_liste, 1.5)
    bild = mische(bild, birke * 1.02, np.maximum(bl, td) * land_hart)
    bild = mische(bild, brand, np.clip(bb + tb, 0, 1) * land_hart * 0.92)
    return bild


def hoehenlinien(F, abstand_m, breite_px, glatt_az=0.35):
    """Kantenglatte Höhenlinien direkt aus dem Höhenfeld (Abstand zur nächsten Isolinie in Pixeln)."""
    S = F['S']
    h = cv2.GaussianBlur(F['hoehe'], (0, 0), max(0.6, glatt_az * S))
    gy, gx = np.gradient(h)                                   # Meter je Pixel
    steig = np.maximum(np.hypot(gx, gy), 1e-4)
    f = h / abstand_m
    d = np.abs(f - np.round(f)) * abstand_m / steig
    return linie(d, breite_px), gx / steig, gy / steig, h


def wasser_innen(F):
    """Binnenwasser (Seen, Flüsse) = Wasser, das nicht offenes Meer ist: nah an Land und von ihm umschlossen."""
    land = F['land']; S = F['S']
    um = cv2.GaussianBlur(land, (0, 0), 6 * S)
    return np.clip((1 - land) * (um > 0.55), 0, 1)


# ---------------------------------------------------------------- Design Pergament
def pergament(F):
    S = F['S']; land = F['land']; ax, ay = koord(F)
    flecken = fbm(ax * 0.012, ay * 0.012, 5, 31); fasern = fbm(ax * 0.6, ay * 0.15, 3, 32)
    papier = np.array((233, 216, 178), np.float32)[None, None, :] * (0.86 + 0.16 * flecken + 0.04 * fasern)[..., None]
    rand = np.clip(np.maximum(np.abs(ax / W - 0.5), np.abs(ay / H - 0.5)) * 2 - 0.8, 0, 1) / 0.2
    papier *= (1 - 0.35 * rand ** 2)[..., None]
    tinte = np.array((62, 40, 22), np.float32)
    sd = kuesten_abstand(land); land_hart = np.clip(sd + 0.5, 0, 1)
    bild = papier * np.array((0.93, 0.96, 1.0), np.float32)        # Meer: kühler
    # Wellenlinien parallel zur Küste
    aussen = (land < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(aussen, cv2.DIST_L2, 5) / S
    for i, t in enumerate((0.9, 1.9, 3.2, 4.9, 7.0)):
        bild = mische(bild, tinte, linie((d - t) * S, max(0.9, 0.09 * S)) * (0.55 - i * 0.09) * (1 - land_hart))
    # Land: Papier etwas heller, weiches Relief, Höhenlinien
    rel = relief(dict(F, hoehe=cv2.GaussianBlur(F['hoehe'], (0, 0), 0.8 * S)), z=1.5)
    landfarbe = papier * 1.04 * np.clip(0.93 + (rel - 0.7) * 0.6, 0.78, 1.04)[..., None]
    bild = mische(bild, landfarbe, land_hart)
    hl, _, _, _ = hoehenlinien(F, 40, max(0.8, 0.07 * S))
    hl5, _, _, _ = hoehenlinien(F, 200, max(1.0, 0.13 * S))
    bild = mische(bild, tinte, np.clip(hl * 0.28 + hl5 * 0.45, 0, 1) * land_hart)
    # Binnenwasser: blasse Lasur mit Tuschekante
    innen = wasser_innen(F)
    bild = mische(bild, np.array((170, 186, 182), np.float32), innen * 0.6)
    # Küste: kräftige Tuschelinie
    bild = mische(bild, tinte, linie(sd, max(1.3, 0.24 * S)))
    # Zonengrenzen: rötliche Tusche
    bild = mische(bild, np.array((128, 42, 30), np.float32), linie(F['grenze'], max(1.1, 0.16 * S)) * land_hart * 0.75)
    # Gebirge und Wälder als Tuschesymbole
    berg, wald = gelaende_masken(F)
    b_liste = symbole(F, 'berg', 2.0, np.clip((berg - 0.2) * 1.5, 0, 1) * 0.85, 101)
    t_liste = symbole(F, 'baum', 1.3, np.clip((wald - 0.25) * 1.5, 0, 1) * 0.5, 202)
    bb, bl = zeichne_berge(F, b_liste, 2.1)
    tb, td = zeichne_baeume(F, t_liste, 1.3)
    bild = mische(bild, landfarbe, np.maximum(bl, td) * land_hart * 0.9)
    bild = mische(bild, tinte, np.clip(bb + tb, 0, 1) * land_hart * 0.85)
    return bild


# ---------------------------------------------------------------- Design Nacht
def nacht(F):
    S = F['S']; land = F['land']; ax, ay = koord(F)
    sd = kuesten_abstand(land); land_hart = np.clip(sd + 0.5, 0, 1)
    wolke = fbm(ax * 0.015, ay * 0.015, 4, 41)
    meer = np.array((10, 16, 28), np.float32)[None, None, :] * (0.85 + 0.35 * wolke)[..., None]
    aussen = (land < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(aussen, cv2.DIST_L2, 5) / S
    glanz = np.exp(-d / 2.5) * (1 - land_hart)
    meer = mische(meer, np.array((30, 70, 100), np.float32), glanz * 0.6)
    # Land: Schieferblau, Relief, beleuchtete Höhenlinien (hell zur Lichtseite, dunkel zur Schattenseite)
    hl, nx, ny, h = hoehenlinien(F, 30, max(1.0, 0.11 * S))
    rel = relief(dict(F, hoehe=h), z=1.4)
    grund = np.array((34, 44, 58), np.float32)[None, None, :] * np.clip(0.75 + (rel - 0.7) * 0.9, 0.5, 1.25)[..., None]
    licht = np.clip(-(nx + ny) * 0.7071, -1, 1)                # Hang zeigt zum Licht (oben links)
    bild = mische(meer, grund, land_hart)
    bild = mische(bild, np.array((150, 175, 200), np.float32), hl * np.clip(licht, 0, 1) * 0.75 * land_hart)
    bild = mische(bild, np.array((8, 12, 20), np.float32), hl * np.clip(-licht, 0, 1) * 0.65 * land_hart)
    innen = wasser_innen(F)
    bild = mische(bild, np.array((14, 40, 64), np.float32), innen * 0.85)
    bild = mische(bild, np.array((120, 190, 225), np.float32), linie(sd, max(1.1, 0.16 * S)) * 0.9)
    bild = mische(bild, np.array((210, 175, 95), np.float32), linie(F['grenze'], max(1.1, 0.15 * S)) * land_hart * 0.85)
    return bild


# ---------------------------------------------------------------- Design Gemälde
def gemaelde(F):
    S = F['S']; land = F['land']; ax, ay = koord(F)
    sd = kuesten_abstand(land); land_hart = np.clip(sd + 0.5, 0, 1)
    # Meer: verwirbelte, gemalte Wolkenschlieren (Domain-Warping, global)
    wx = ax + (fbm(ax * 0.012, ay * 0.012, 3, 51) - 0.5) * 60; wy = ay + (fbm(ax * 0.012, ay * 0.012, 3, 52) - 0.5) * 60
    wolken = fbm(wx * 0.02, wy * 0.02, 5, 53)
    schl = fbm((ax + (wolken - 0.5) * 30) * 0.08, (ay + (wolken - 0.5) * 30) * 0.08, 4, 54)
    tief, mitte = np.array((9, 24, 44), np.float32), np.array((18, 52, 82), np.float32)
    meer = mische(np.broadcast_to(tief, land.shape + (3,)).copy(), mitte, np.clip(wolken * 1.4 - 0.25, 0, 1))
    meer = mische(meer, np.array((28, 70, 104), np.float32), np.clip(schl * 1.8 - 1.0, 0, 1) * 0.35)
    aussen = (land < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(aussen, cv2.DIST_L2, 5) / S
    meer = mische(meer, np.array((38, 112, 132), np.float32), np.clip(1 - d / 8, 0, 1) ** 1.6 * 0.85)
    meer = mische(meer, np.array((70, 160, 168), np.float32), np.clip(1 - d / 1.6, 0, 1) ** 2 * 0.7)
    meer += ((fbm(ax * 3, ay * 3, 2, 55) - 0.5) * 8)[..., None]
    # Land: Minimap-Gelände, malerisch geglättet, kräftige Farben, echtes Relief
    u8 = cv2.bilateralFilter(F['mini'], 5, 22, max(2, S * 0.25))
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08 + 4, 0, 255); hsv[..., 2] = np.clip((hsv[..., 2] - 128) * 1.05 + 136, 0, 255)
    lrgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    lrgb = np.clip(lrgb + (lrgb - cv2.GaussianBlur(lrgb, (0, 0), 0.8 * S)) * 0.6, 0, 255)
    rel = relief(dict(F, hoehe=cv2.GaussianBlur(F['hoehe'], (0, 0), 0.25 * S)), z=1.6)
    lrgb *= np.clip(0.86 + (rel - 0.7) * 0.8, 0.62, 1.22)[..., None]
    lrgb *= (0.93 + 0.14 * fbm(ax * 0.5, ay * 0.5, 3, 56))[..., None]
    innen = np.clip(1 - np.exp(-np.maximum(sd, 0) / (1.3 * S)), 0, 1)
    lrgb = mische(lrgb * 0.72, lrgb, np.clip(innen * 1.4, 0, 1))
    # Zusammensetzen: Schatten, Land, Gischt
    ls = np.roll(np.roll(land_hart, int(1.0 * S), 0), int(0.7 * S), 1)
    bild = mische(meer, meer * 0.45, np.clip(cv2.GaussianBlur(ls, (0, 0), 1.3 * S) - land_hart, 0, 1) * 0.8)
    bild = mische(bild, lrgb, land_hart)
    bild = mische(bild, np.array((215, 235, 230), np.float32), linie(sd + 0.35 * S, max(1.0, 0.25 * S)) * 0.5 * (1 - land_hart))
    # Mahlstrom
    mx, my, R = 500.0, 335.0, 105.0
    r = np.hypot(ax - mx, ay - my) / R + 1e-6
    if (r < 1.05).any():
        th = np.arctan2(ay - my, ax - mx); phi = th + 2.6 * np.log(r)
        struktur = fbm(ax * 0.05, ay * 0.05, 5, 57)
        arme = np.clip((0.5 + 0.5 * np.cos(3 * phi + 5.0 * struktur)) * 1.25 - 0.15, 0, 1) ** 1.4
        fein = 0.5 + 0.5 * np.cos(22 * phi + 9.0 * fbm(ax * 0.3, ay * 0.3, 3, 58))
        zer = fbm(ax * 0.18, ay * 0.18, 4, 59)
        gischt = np.clip(arme * (0.45 + 0.55 * fein) * (0.6 + 0.8 * zer) * (1.25 - r) * 1.5, 0, 1)
        gischt *= np.clip((1 - r) / 0.55 + (zer - 0.5) * 0.8, 0, 1) ** 1.5 * np.clip((r - 0.05) / 0.15, 0, 1)
        sog = np.clip(1 - r, 0, 1) ** 1.6
        bild = mische(bild, bild * 0.35, sog * 0.85 * (1 - land_hart))
        bild = mische(bild, np.array((18, 44, 70), np.float32), np.clip(1 - r, 0, 1) ** 0.8 * 0.5 * (1 - land_hart))
        bild = mische(bild, np.array((200, 228, 234), np.float32), gischt * 0.92 * (1 - land_hart))
        bild = mische(bild, np.array((255, 120, 40), np.float32), np.exp(-(r / 0.07) ** 2) * 0.95)
        bild = mische(bild, np.array((255, 230, 160), np.float32), np.exp(-(r / 0.025) ** 2))
    vig = ((ax / W - 0.5) ** 2 + (ay / H - 0.5) ** 2) * 1.6
    bild *= np.clip(1.05 - vig, 0.55, 1)[..., None].astype(np.float32)
    return bild


def holzkarte(F):
    """Holzkarte im Stil der geschichteten Lasercut-Karte (werkzeuge/stil_holzkarte.py, Variante b)."""
    from stil_holzkarte import holzkarte as hk, VARIANTEN
    return hk(F, **VARIANTEN['b'])


DESIGNS = {'holz': holz, 'pergament': pergament, 'nacht': nacht, 'gemaelde': gemaelde, 'holzkarte': holzkarte}
RAND = {'holz': 32, 'pergament': 12, 'nacht': 10, 'gemaelde': 12, 'holzkarte': 40}   # Rand in Azeroth-Pixeln (größte Reichweite je Design)


# ---------------------------------------------------------------- Kacheln rechnen
def kachel(args):
    name, S, sp, ze, ziel = args
    R = int(RAND[name] * S)
    F = felder(S, sp, ze, R)
    bild = DESIGNS[name](F)[R:R + KH, R:R + KW]
    Image.fromarray(np.clip(bild, 0, 255).astype(np.uint8)).save(ziel, 'WEBP', quality=88 if S <= 8 else 84, method=5)
    return ziel


def stufe(name, S, prozesse=12):
    from multiprocessing import Pool
    ordner = os.path.join(D, f'design_{name}', str(S)); os.makedirs(ordner, exist_ok=True)
    auftraege = [(name, S, sp, ze, os.path.join(ordner, f'{sp}_{ze}.webp')) for ze in range(S) for sp in range(S)]
    with Pool(prozesse) as p:
        for i, _ in enumerate(p.imap_unordered(kachel, auftraege)):
            if i % 16 == 0:
                print(f'  {name} S={S}: {i + 1}/{len(auftraege)}', flush=True)
    if S == 8:
        gesamt = Image.new('RGB', (KW * 8, KH * 8))
        for ze in range(8):
            for sp in range(8):
                gesamt.paste(Image.open(os.path.join(ordner, f'{sp}_{ze}.webp')), (sp * KW, ze * KH))
        gesamt.resize(UEBERSICHT, Image.LANCZOS).save(os.path.join(D, f'design_{name}.webp'), 'WEBP', quality=88, method=6)
    schreibe_hd()
    print(f'  {name} S={S} fertig')


def schreibe_hd():
    """Schreibt, welche Auflösungsstufen je Design vorhanden sind:
    docs/daten/stufen.js – Stufen bis 16 (online, im Repository)
    docs/daten/hd.js     – höhere Stufen, nur auf diesem Rechner (siehe .gitignore)"""
    import json
    online, lokal = {}, {}
    for d in sorted(os.listdir(D)):
        p = os.path.join(D, d)
        if d.startswith('design_') and os.path.isdir(p):
            st = sorted(int(x) for x in os.listdir(p) if x.isdigit() and len(os.listdir(os.path.join(p, x))) == int(x) ** 2)
            if d == 'design_holzfoto':          # privat: nie in die Online-Liste
                lokal[d[7:]] = st; continue
            if [x for x in st if x <= 16]:
                online[d[7:]] = [x for x in st if x <= 16]
            if [x for x in st if x > 16]:
                lokal[d[7:]] = [x for x in st if x > 16]
    for datei, var, inhalt, text in (('stufen.js', 'STUFEN', online, 'Auflösungsstufen der Designs (online)'),
                                     ('hd.js', 'HD', lokal, 'höhere Auflösungsstufen, die nur auf diesem Rechner liegen')):
        with open(os.path.join(PROJ, 'docs', 'daten', datei), 'w', encoding='utf-8') as fh:
            fh.write('// erzeugt von werkzeuge/stile.py – ' + text + chr(10))
            fh.write('window.' + var + ' = ' + json.dumps(inhalt) + ';' + chr(10))


if __name__ == '__main__':
    namen = sys.argv[1].split(',')
    if len(sys.argv) > 2 and sys.argv[2] == 'probe':
        sp, ze = int(sys.argv[3]), int(sys.argv[4]); S = int(sys.argv[5]) if len(sys.argv) > 5 else 8
        ziel = os.path.join(os.environ.get('PROBE', '.'), f'probe_{namen[0]}_{S}_{sp}_{ze}.webp')
        print(kachel((namen[0], S, sp, ze, ziel)))
    else:
        for S in [int(a) for a in sys.argv[2:]] or [8]:
            for n in namen:
                stufe(n, S, prozesse=int(os.environ.get('PROZESSE', 12)))   # Stufe 16 Holzkarte: PROZESSE=4 (Speicher)
