"""Design „Holzkarte“ für WoW Forever – Stil einer geschichteten, lasergeschnittenen Holzkarte, gerendert aus den echten
Forever-Geländedaten (karte_felder.felder). Eigene Umsetzung: Die Fotos der gekauften Holzkarte dienen nur als Stilvorlage.

Grundgedanke (Rückmeldung 01.12.2026): Schwarz wird nicht gemalt, es entsteht aus der Struktur. Die Karte ist ein
Höhenmodell aus Sperrholzlagen; Licht fällt von rechts oben, höhere Stücke werfen Schatten nach links unten, enge
Spalten (Schlitze im Meer, Flüsse) liegen im Schatten und wirken deshalb schwarz.

Höhenmodell H in Lagen (1 Lage ≈ 3 mm):
  Meer      0 … n+5 Grundplatte (unter dem Mahlstrom rot), 4 Hochsee-Lagen aus dem globalen Landabstand, n Küstenlagen;
                    alle gleich gebeizt, fließende Schnittkanten, kometenförmige Aussparungen entlang der Strömung
  Land      n + 7   helles Birkenholz; Flüsse/Seen sind Löcher bis auf eine Meereslage (schmal → schwarz, breit → blau)
  Gebirge   + 1.6   eigene Stücke mit zackigem Rand aus gravierten Pyramiden (Lichtflanke hell, Schattenflanke dunkel)
Licht: Schlagschatten per Strahlverfolgung, Verschattung in engen Spalten, verkohlte Laserschnittkanten.

holzkarte(F, **parameter) liefert ein RGB-Float-Bild (wie die Funktionen in stile.py).
Musterkachel: python werkzeuge/stil_holzkarte.py muster [ziel] [varianten]
"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karte_felder import felder, KW, KH, PROJ
from stile import fbm, mische, linie, kuesten_abstand, koord, gelaende_masken, symbole

RAND_AZ = 40          # größte Reichweite (Meereslagen) in Azeroth-Pixeln

VARIANTEN = {
    # a: Licht wie auf dem Foto (rechts oben, mittlere Höhe), 6 Meereslagen
    'a': dict(stufen=(32, 24, 17, 11, 6.5, 3.0), schatten_az=1.3, schatten=0.72),
    # b: flacheres Licht → längere Schatten, kräftigere Tiefe
    'b': dict(stufen=(32, 24, 17, 11, 6.5, 3.0), schatten_az=3.2, schatten=0.8, berg_schwelle=0.47),
}

BEIZE = np.array((104, 150, 166), np.float32)      # blaugraue Beize (alle Meereslagen gleich)
BIRKE = np.array((238, 228, 210), np.float32)
BRAND = np.array((70, 48, 32), np.float32)          # Gravur / verkohlte Schnittkante
LICHT_ZU = np.array((0.6, -0.8), np.float32)        # Richtung zum Licht im Bild (x rechts, y unten): rechts oben


def maserung(ax, ay, seed):
    """Sperrholz-Maserung, waagerecht verlaufend (Azeroth-Koordinaten → nahtlos)."""
    w = (fbm(ax * 0.015, ay * 0.04, 4, seed) - 0.5) * 18
    jahr = 0.5 + 0.5 * np.sin((ay + w) * 0.9 + fbm(ax * 0.05, ay * 0.3, 3, seed + 1) * 8)
    fein = fbm(ax * 0.15, ay * 4.0, 3, seed + 2)
    flecken = fbm(ax * 0.06, ay * 0.06, 3, seed + 3)
    return np.clip(jahr ** 4 * 0.35 + fein * 0.35 + flecken * 0.3, 0, 1)   # 0..1


def weich(maske_abstand, aa):
    """Kantenglatte 0..1-Maske aus einem Abstandsfeld (positiv = innen)."""
    return np.clip(maske_abstand / aa * 0.5 + 0.5, 0, 1)


def schlagschatten(H, S, laenge_az, proben=18):
    """0..1: Pixel liegt im Schatten eines höheren Stücks in Richtung Licht. laenge_az = Schattenlänge je Lage."""
    dx, dy = LICHT_ZU
    smax = np.zeros_like(H)
    maxlen = laenge_az * S * 3.2
    for k in np.linspace(0.5, maxlen, proben):
        M = np.float32([[1, 0, -dx * k], [0, 1, -dy * k]])               # holt H(p + k·LICHT_ZU)
        vers = cv2.warpAffine(H, M, (H.shape[1], H.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        smax = np.maximum(smax, vers - H - k / (laenge_az * S))
    return np.clip(smax * 2.0, 0, 1)


def spaltenschatten(H, S):
    """Verschattung in Vertiefungen: je enger und tiefer, desto dunkler (mehrere Maßstäbe)."""
    ao = np.zeros_like(H)
    for r, g in ((0.35, 0.55), (1.0, 0.35), (3.0, 0.15)):
        ao += np.clip(cv2.GaussianBlur(H, (0, 0), r * S) - H, 0, 3) * g
    return np.clip(ao, 0, 1)


MAHLSTROM = (500.0, 335.0, 110.0)                   # Mitte x, y und Radius in Azeroth-Pixeln
ROT = np.array((150, 46, 40), np.float32)           # rot gebeizte Grundplatte unter dem Mahlstrom


def _band(f, grad_az):
    """Abstand (Azeroth-Pixel) zur nächsten ganzzahligen Höhenlinie des Feldes f (Gradient je Azeroth-Pixel gegeben)."""
    return np.abs(f - np.round(f)) / (grad_az + 1e-6)


def stroemung(ax, ay, S, seed):
    """Strömungslinien im Meer als Abstandsfeld: um den Mahlstrom spiralförmig, sonst wellig quer.
    Liefert (Abstand zur Linie, Mahlstrom-Gewicht 0..1, r relativ zum Mahlstrom-Radius)."""
    mx, my, R = MAHLSTROM
    r = np.hypot(ax - mx, ay - my) / R + 1e-4
    th = np.arctan2(ay - my, ax - mx)
    arme, dreh = 5, 1.9
    verz = (fbm(ax * 0.03, ay * 0.03, 3, seed) - 0.5) * 0.8
    spirale = arme * (th + dreh * np.log(r) + verz) / (2 * np.pi)       # ganzzahlige Armzahl → Naht bei ±π unsichtbar
    g_spirale = arme / (2 * np.pi) * np.sqrt(1 + dreh ** 2) / (r * R)    # Gradient analytisch (keine Naht)
    wx = (fbm(ax * 0.02, ay * 0.02, 3, seed + 1) - 0.5) * 40
    quer = (ay + wx + 10 * np.sin(ax * 0.012)) / 15.0                     # Linien ca. alle 15 Azeroth-Pixel
    gy, gx = np.gradient(quer)
    w = np.clip((1.5 - r) / 0.4, 0, 1)
    return np.where(w > 0.5, _band(spirale, g_spirale), _band(quer, np.hypot(gx, gy) * S)), w, r


def pinselstriche(ax, ay, S, seed, wm, r):
    """Kometenförmige Aussparungen entlang der Strömung: Breite (Azeroth-Pixel) je Ort, an den Enden spitz.
    Am Mahlstrom durchgehende, breite Arme (zur Mitte hin dicker), draußen vereinzelte Striche."""
    lage = fbm(ax * 0.05, ay * 0.05, 3, seed + 2)
    draussen = np.clip((lage - 0.64) * 4.5, 0, 1) ** 0.8 * (0.35 + 1.1 * fbm(ax * 0.03, ay * 0.03, 2, seed + 3))
    arm = np.clip((lage - 0.28) * 3, 0, 1) * (1.2 + 11 * np.clip(1.15 - r, 0, 1) ** 1.4)
    return draussen * (1 - wm) + arm * wm


_GLOBAL = {}


def meeresabstand_global():
    """Abstand zum nächsten Land in Azeroth-Pixeln für die ganze Karte (1 Pixel = 1 Azeroth-Pixel), zwischengespeichert."""
    if 'd' not in _GLOBAL:
        p = os.path.join(PROJ, 'daten', 'abgeleitet', 'holz_meeresabstand.npy')
        if os.path.exists(p):
            _GLOBAL['d'] = np.load(p)
        else:
            from karte_felder import W, H
            # Stufe 2 (4 Kacheln) zusammensetzen und auf 1 Pixel je Azeroth-Pixel verkleinern
            gesamt = np.zeros((H * 2, W * 2), np.float32)
            for sp in range(2):
                for ze in range(2):
                    gesamt[ze * H:(ze + 1) * H, sp * W:(sp + 1) * W] = felder(2, sp, ze, 0)['land']
            land = cv2.resize(gesamt, (W, H), interpolation=cv2.INTER_AREA)
            d = cv2.distanceTransform((land < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
            np.save(p, d); _GLOBAL['d'] = d
    return _GLOBAL['d']


def sumpfnetze(binnen, S):
    """Maske (0..1) für Gewässernetze aus vielen kleinen Tümpeln (Wabenmuster, z. B. Sümpfe des Elends).
    Erkennung: Die Wasserfläche füllt ihren eigenen Umriss nur zu einem kleinen Teil aus."""
    bw = (binnen > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    weg = np.zeros(bw.shape, np.float32)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w * h < (6 * S) ** 2:
            continue
        teil = (lab[y:y + h, x:x + w] == i).astype(np.uint8)
        kont, _ = cv2.findContours(teil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        voll = np.zeros_like(teil); cv2.drawContours(voll, kont, -1, 1, -1)
        if a / max(1, voll.sum()) < 0.45:
            weg[y:y + h, x:x + w] = np.maximum(weg[y:y + h, x:x + w], teil)
    return cv2.GaussianBlur(weg, (0, 0), 0.3 * S)


def pyramiden(F, maske, groesse_az, seed):
    """Gravierte Pyramiden wie auf den Gebirgsstücken: Fläche (Stückform), Helligkeit der Flanken, Brandlinien."""
    S = F['S']; h, w = maske.shape; u = 3
    flaeche = Image.new('L', (w * u, h * u), 0); wert = Image.new('L', (w * u, h * u), 0); brand = Image.new('L', (w * u, h * u), 0)
    df, dw, db = ImageDraw.Draw(flaeche), ImageDraw.Draw(wert), ImageDraw.Draw(brand)
    # Größe wie auf der Holzkarte: einzelne Gipfel ca. 4–7 Azeroth-Pixel breit, Reihe hinter Reihe, gut lesbar
    for px, py, g in symbole(F, 'berg', groesse_az * 0.46, maske, seed):     # nach y sortiert: hintere zuerst
        g2 = (g * 7.31) % 1
        s = groesse_az * S * (0.75 + 0.5 * g) * u; x, y = px * u, py * u
        lw = max(1, round(0.045 * groesse_az * S * u))
        sp = (x + (g2 - 0.5) * s * 0.18, y - s * (0.62 + 0.2 * g2))
        l, r = (x - s * 0.5, y + s * 0.32), (x + s * 0.5, y + s * 0.32)
        m = (sp[0] * 0.35 + x * 0.65 + s * 0.05, y + s * 0.32)           # Fuß des Grats
        df.polygon([l, sp, r], fill=255)
        db.polygon([l, sp, r], fill=0)                                   # vorderer Gipfel verdeckt Linien der hinteren
        dw.polygon([sp, r, m], fill=245)                                 # Lichtflanke (rechts, Licht von rechts oben)
        dw.polygon([l, sp, m], fill=95)                                  # Schattenflanke (links)
        for t in (0.35, 0.55, 0.75):                                     # feine Gravurlinien auf der Schattenflanke
            a_ = (sp[0] + (l[0] - sp[0]) * t, sp[1] + (l[1] - sp[1]) * t); b_ = (sp[0] + (m[0] - sp[0]) * t, sp[1] + (m[1] - sp[1]) * t)
            db.line([a_, b_], fill=120, width=max(1, lw // 2))
        db.line([sp, m], fill=170, width=max(1, lw // 2))
        db.line([l, sp, r], fill=235, width=lw, joint='curve')
    zu = lambda im: np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    return zu(flaeche), zu(wert), zu(brand)


# ---------------------------------------------------------------- Dekoration (eigener Entwurf)
SCHRIFT = os.path.join(PROJ, 'docs', 'schriften', 'UncialAntiqua-Regular.ttf')
BEIZE_BRAUN = np.array((168, 118, 78), np.float32)   # braun gebeizte Wappenplatten
MEERE = [('Das große Meer', 500, 522, 0), ('Das verhüllte Meer', 38, 334, -90), ('Das Verbotene Meer', 964, 334, 90),
         ('Die südlichen Meere', 506, 646, 0)]   # wie im Client; Mahlstrom ohne Namen (Beschluss 09.12.2026)
KOMPASS = (452.0, 110.0, 36.0)
WAPPEN = [('horde', 428.0, 592.0, 40.0), ('allianz', 584.0, 592.0, 40.0)]
SCHILDER = [(('AZEROTH',), 501.0, 37.0, 26.0),                     # (Zeilen, x, y, Schriftgröße) in Azeroth-Pixeln
            (('KALIMDOR',), 232.0, 614.0, 13.0),
            (('ÖSTLICHE', 'KÖNIGREICHE'), 630.0, 500.0, 11.0)]


class Leinwand:
    """Zeichnet in Azeroth-Koordinaten auf eine Kachel (überabgetastet) und liefert eine 0..1-Maske."""
    def __init__(self, F, u=2):
        self.S, self.ox, self.oy, self.u = F['S'], F['ox'], F['oy'], u
        self.h, self.w = F['hoehe'].shape
        self.im = Image.new('L', (self.w * u, self.h * u), 0); self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return ((x * self.S - self.ox) * self.u, (y * self.S - self.oy) * self.u)

    def l(self, az):
        return az * self.S * self.u

    def text(self, t, x, y, groesse_az, winkel=0, fill=255):
        f = ImageFont.truetype(SCHRIFT, max(4, int(self.l(groesse_az))))
        b = f.getbbox(t); tw, th = b[2] - b[0] + 8, b[3] - b[1] + 8
        tmp = Image.new('L', (tw, th), 0); ImageDraw.Draw(tmp).text((4 - b[0], 4 - b[1]), t, font=f, fill=fill)
        if winkel:
            tmp = tmp.rotate(-winkel, expand=True, resample=Image.BICUBIC)
        px, py = self.p(x, y)
        self.im.paste(tmp, (int(px - tmp.width / 2), int(py - tmp.height / 2)), tmp)

    def maske(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255


def _sichtbar(F, x0, y0, x1, y1):
    S = F['S']; h, w = F['hoehe'].shape
    return x1 * S > F['ox'] and x0 * S < F['ox'] + w and y1 * S > F['oy'] and y0 * S < F['oy'] + h


def _logo(F, name, cx, cy, rr):
    """Fraktionswappen aus dem Client (256 px) auf die Kachel abbilden: (Alpha, Blau-Anteil)."""
    p = os.path.join(PROJ, 'daten', 'roh', 'symbole', 'Timer_%s-Logo.png' % ('Alliance' if name == 'allianz' else 'Horde'))
    a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
    ax, ay = koord(F)
    u = ((ax - cx) / (2 * rr) + 0.5) * a.shape[1] - 0.5; v = ((ay - cy) / (2 * rr) + 0.5) * a.shape[0] - 0.5
    rem = lambda k: cv2.remap(np.ascontiguousarray(a[..., k]), u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderValue=0)
    alpha = np.clip((rem(3) - 0.5) * 4 + 0.5, 0, 1)
    blau = np.clip((rem(2) - np.maximum(rem(0), rem(1)) - 0.05) * 5, 0, 1) * alpha
    return alpha, blau


def dekoration(F, land):
    """Liste von Stücken: maske (0..1), hoehe (Lagen; None = Gravur), farbe (RGB oder None), gravur (0..1 oder None)."""
    from karte_felder import W, H as HH
    teile = []
    # Rahmen: Band rundum, eingravierte Innenlinie, Flechtwerk-Ecken (eigener Entwurf: verschränkte Quadrate)
    lw = Leinwand(F); lw.d.rectangle([0, 0, lw.w * lw.u, lw.h * lw.u], fill=255)
    lw.d.rounded_rectangle([*lw.p(15, 15), *lw.p(W - 15, HH - 15)], radius=lw.l(6), fill=0)
    zelle = 9.0
    segmente = [((1, 1), (7, 1)), ((7, 1), (7, 7)), ((7, 7), (1, 7)), ((1, 7), (1, 1)),
                ((3, 3), (5, 3)), ((5, 3), (5, 5)), ((5, 5), (3, 5)), ((3, 5), (3, 3)),
                ((4, 0), (4, 3)), ((4, 5), (4, 8)), ((0, 4), (3, 4)), ((5, 4), (8, 4)),
                ((1, 3), (2, 3)), ((2, 3), (2, 2)), ((2, 2), (3, 2)), ((3, 2), (3, 1)),
                ((5, 1), (5, 2)), ((5, 2), (6, 2)), ((6, 2), (6, 3)), ((6, 3), (7, 3)),
                ((7, 5), (6, 5)), ((6, 5), (6, 6)), ((6, 6), (5, 6)), ((5, 6), (5, 7)),
                ((3, 7), (3, 6)), ((3, 6), (2, 6)), ((2, 6), (2, 5)), ((2, 5), (1, 5))]
    for ex, ey, sx, sy in ((6, 6, 1, 1), (W - 6, 6, -1, 1), (6, HH - 6, 1, -1), (W - 6, HH - 6, -1, -1)):
        if not _sichtbar(F, min(ex, ex + sx * 8 * zelle) - 5, min(ey, ey + sy * 8 * zelle) - 5, max(ex, ex + sx * 8 * zelle) + 5, max(ey, ey + sy * 8 * zelle) + 5):
            continue
        for (a, b) in segmente:
            p1 = lw.p(ex + sx * a[0] * zelle, ey + sy * a[1] * zelle); p2 = lw.p(ex + sx * b[0] * zelle, ey + sy * b[1] * zelle)
            lw.d.line([p1, p2], fill=255, width=int(lw.l(2.8)))
            for q in (p1, p2):
                r_ = lw.l(1.4); lw.d.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=255)
    rahmen = lw.maske()
    # Unterplatte unter den Flechtwerk-Ecken: Löcher zeigen blaues Holz eine Lage tiefer statt tiefer Schwärze
    up = Leinwand(F)
    for ex, ey, sx, sy in ((6, 6, 1, 1), (W - 6, 6, -1, 1), (6, HH - 6, 1, -1), (W - 6, HH - 6, -1, -1)):
        x0, x1 = sorted((ex, ex + sx * 8 * zelle)); y0, y1 = sorted((ey, ey + sy * 8 * zelle))
        up.d.rectangle([*up.p(x0, y0), *up.p(x1, y1)], fill=255)
    teile.append(dict(maske=up.maske(), hoehe=land - 3.5, farbe=None, gravur=None))
    g = Leinwand(F); g.d.rounded_rectangle([*g.p(9, 9), *g.p(W - 9, HH - 9)], radius=g.l(4), outline=255, width=int(g.l(0.7)))
    teile.append(dict(maske=rahmen, hoehe=land - 2.5, farbe=BIRKE, gravur=g.maske() * rahmen))
    # Schilder (Titel „Azeroth“, Kontinente): Platte mit spitzen Enden in zwei Lagen, darauf erhabene, dunkel gebeizte Buchstaben
    for zeilen, sx_, sy_, gr_ in SCHILDER:
        bw = max(len(z_) for z_ in zeilen) * gr_ * 0.62 / 2 + gr_ * 0.9; bh = len(zeilen) * gr_ * 0.62 + gr_ * 0.5
        if not _sichtbar(F, sx_ - bw - 15, sy_ - bh - 10, sx_ + bw + 15, sy_ + bh + 10):
            continue
        for rand_, hoehe_ in ((3.0, land + 1.0), (0.0, land + 1.8)):
            pl = Leinwand(F); a_, b_ = bw + rand_, bh + rand_
            pl.d.polygon([pl.p(sx_ - a_ - b_ * 0.6, sy_), pl.p(sx_ - a_, sy_ - b_), pl.p(sx_ + a_, sy_ - b_), pl.p(sx_ + a_ + b_ * 0.6, sy_),
                          pl.p(sx_ + a_, sy_ + b_), pl.p(sx_ - a_, sy_ + b_)], fill=255)
            teile.append(dict(maske=pl.maske(), hoehe=hoehe_, farbe=BIRKE if rand_ == 0 else BEIZE_BRAUN * 0.85, gravur=None))
        sc = Leinwand(F)
        for k_, z_ in enumerate(zeilen):
            sc.text(z_, sx_, sy_ + (k_ - (len(zeilen) - 1) / 2) * gr_ * 0.95 + 1, gr_)
        teile.append(dict(maske=sc.maske(), hoehe=land + 2.6, farbe=BEIZE_BRAUN * 0.75, gravur=None))
    # Kompassrose: acht Spitzen (jede Spitze halb eingebrannt → plastisch), Ring, Himmelsrichtungen eingraviert
    kx, ky, kr = KOMPASS
    if _sichtbar(F, kx - kr - 12, ky - kr - 12, kx + kr + 12, ky + kr + 12):
        st, br = Leinwand(F), Leinwand(F)
        for i in range(8):
            wnk = i * math.pi / 4 - math.pi / 2; lang = kr if i % 2 == 0 else kr * 0.58; breit = kr * (0.17 if i % 2 == 0 else 0.12)
            sp = (kx + math.cos(wnk) * lang, ky + math.sin(wnk) * lang)
            l_ = (kx + math.cos(wnk - math.pi / 2) * breit, ky + math.sin(wnk - math.pi / 2) * breit)
            r_ = (kx + math.cos(wnk + math.pi / 2) * breit, ky + math.sin(wnk + math.pi / 2) * breit)
            st.d.polygon([st.p(*sp), st.p(*l_), st.p(kx, ky), st.p(*r_)], fill=255)
            br.d.polygon([br.p(*sp), br.p(*l_), br.p(kx, ky)], fill=255)
        rr0, rr1 = kr * 0.62, kr * 0.74
        st.d.ellipse([*st.p(kx - rr1, ky - rr1), *st.p(kx + rr1, ky + rr1)], fill=255)
        st.d.ellipse([*st.p(kx - rr0, ky - rr0), *st.p(kx + rr0, ky + rr0)], fill=0)
        for i in range(8):                                                # Spitzen über den Ring legen
            wnk = i * math.pi / 4 - math.pi / 2; lang = kr if i % 2 == 0 else kr * 0.58; breit = kr * (0.17 if i % 2 == 0 else 0.12)
            pts = [(kx + math.cos(wnk) * lang, ky + math.sin(wnk) * lang), (kx + math.cos(wnk - math.pi / 2) * breit, ky + math.sin(wnk - math.pi / 2) * breit),
                   (kx, ky), (kx + math.cos(wnk + math.pi / 2) * breit, ky + math.sin(wnk + math.pi / 2) * breit)]
            st.d.polygon([st.p(*q) for q in pts], fill=255)
        teile.append(dict(maske=st.maske(), hoehe=land + 1.0, farbe=BIRKE, gravur=br.maske() * 0.85))
        bu = Leinwand(F)
        for t, wnk in (('N', -90), ('O', 0), ('S', 90), ('W', 180)):
            bu.text(t, kx + math.cos(math.radians(wnk)) * (kr + 7), ky + math.sin(math.radians(wnk)) * (kr + 7), 8)
        teile.append(dict(maske=bu.maske(), hoehe=None, farbe=None, gravur=bu.maske(), gfarbe=np.array((34, 58, 70), np.float32)))
    # Wappen: braun gebeizte Rundplatte mit eingravierter Randlinie, darauf das Wappen als helles, erhabenes Stück
    for name, cx, cy, rr in WAPPEN:
        if not _sichtbar(F, cx - rr - 4, cy - rr - 4, cx + rr + 4, cy + rr + 4):
            continue
        pl, rl = Leinwand(F), Leinwand(F)
        zacken = []
        for i in range(48):                                               # Rand mit kleinen Zacken (Schild)
            wnk = i * 2 * math.pi / 48; rad = rr * (1.0 if i % 2 == 0 else 0.95)
            zacken.append(pl.p(cx + math.cos(wnk) * rad, cy + math.sin(wnk) * rad))
        pl.d.polygon(zacken, fill=255)
        rl.d.ellipse([*rl.p(cx - rr * 0.86, cy - rr * 0.86), *rl.p(cx + rr * 0.86, cy + rr * 0.86)], outline=255, width=int(rl.l(0.8)))
        teile.append(dict(maske=pl.maske(), hoehe=land + 1.0, farbe=BEIZE_BRAUN, gravur=rl.maske()))
        alpha, blau = _logo(F, name, cx, cy, rr * 0.84)
        teile.append(dict(maske=alpha, hoehe=land + 2.0, farbe=BIRKE, gravur=blau * 0.8))
    # Meeresnamen: eingraviert
    mn = Leinwand(F)
    for t, x, y, wnk in MEERE:
        if _sichtbar(F, x - 90, y - 90, x + 90, y + 90):
            mn.text(t, x, y, 12, wnk)
    m = mn.maske()
    if m.max() > 0:
        teile.append(dict(maske=m, hoehe=None, farbe=None, gravur=m, gfarbe=np.array((34, 58, 70), np.float32)))
    return teile


def holzkarte(F,stufen=(32, 24, 17, 11, 6.5, 3.0), schatten_az=1.3, schatten=0.72, berg_schwelle=0.42):
    S = F['S']; land = F['land']; ax, ay = koord(F)
    aa = 0.7 / S
    n = len(stufen)
    # Sumpf-Waben (viele winzige Inseln zwischen dünnen Wasserlinien) werden zu Land: hohe Kantendichte mitten im Land
    lb = (land > 0.5).astype(np.uint8)
    kdichte = cv2.GaussianBlur((cv2.morphologyEx(lb, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0).astype(np.float32), (0, 0), 2 * S)
    sumpf = np.clip((kdichte - 0.12) / 0.04, 0, 1) * (cv2.GaussianBlur(lb.astype(np.float32), (0, 0), 4 * S) > 0.5)
    land = np.maximum(land, cv2.GaussianBlur(sumpf, (0, 0), 0.5 * S))
    # ---- Meer: Lagen um das Land, jede mit eigener, fließender Schnittführung
    aussen = (land < 0.5).astype(np.uint8)
    d = cv2.distanceTransform(aussen, cv2.DIST_L2, 5) / S
    wx = (fbm(ax * 0.05, ay * 0.05, 4, 31) - 0.5) * 2; wy = (fbm(ax * 0.05, ay * 0.05, 4, 32) - 0.5) * 2
    rampe = np.clip(d / 3, 0, 1)
    H = np.full(land.shape, 1.0, np.float32)                               # Grundplatte (0) + 1 Lage überall
    # Hochsee-Lagen: über das ganze Meer, aus dem globalen Landabstand, frei fließende Kanten
    Dg = cv2.remap(meeresabstand_global(), (ax - 0.5).astype(np.float32), (ay - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for j, L in enumerate((120, 85, 58, 40)):
        fliess = (fbm(ax * 0.011 + wx * 0.6, ay * 0.028 + wy * 0.6, 4, 61 + 5 * j) - 0.5) * (0.75 * L)
        fein = (fbm(ax * 0.06, ay * 0.06, 3, 62 + 5 * j) - 0.5) * 3
        H += weich(L - (Dg + fliess + fein), aa)
    for i, t in enumerate(stufen):
        zug = (fbm(ax * 0.025 + wx, ay * 0.09 + wy, 4, 33 + 7 * i) - 0.5) * (6 + 0.5 * t)
        fein = (fbm(ax * 0.28, ay * 0.28, 3, 34 + 7 * i) - 0.5) * 2.4
        H += weich(t - (d + (zug + fein) * rampe), aa)
    # Aussparungen entlang der Strömung bis auf die Grundplatte; am Mahlstrom breiter (rote Platte sichtbar)
    abst, wm, r = stroemung(ax, ay, S, 81)
    breite = pinselstriche(ax, ay, S, 81, wm, r)
    loch = weich(breite - abst, aa) * (breite > 0.08) * np.clip((d - 4) / 3, 0, 1)
    loch = np.maximum(loch, weich((0.07 - r) * MAHLSTROM[2], aa))         # Auge des Mahlstroms
    H *= 1 - loch
    # ---- Land: erhabenes Birkenstück; Gewässer im Land sind Löcher bis auf die oberste Meereslage
    sd = kuesten_abstand(land); land_hart = np.clip(sd + 0.5, 0, 1)
    binnen = np.clip(0.5 - sd, 0, 1) * (cv2.GaussianBlur(land_hart, (0, 0), 6 * S) > 0.55)
    binnen *= 1 - sumpfnetze(binnen, S)
    oben = land_hart + binnen
    H = H * (1 - oben) + (n + 7.0) * land_hart + (n + 5.0) * binnen     # über Grundplatte + 4 Hochsee- + n Küstenlagen
    # ---- Gebirge: Stücke aus gravierten Pyramiden, Rand folgt den Pyramiden (zackig)
    berg, _ = gelaende_masken(F)
    bm = cv2.GaussianBlur(berg, (0, 0), 1.8 * S) + (fbm(ax * 0.2, ay * 0.2, 3, 36) - 0.5) * 0.1
    wahl = ((bm > berg_schwelle) & (land_hart > 0.5) & (binnen < 0.5)).astype(np.uint8)
    nk, lab_, st_, _ = cv2.connectedComponentsWithStats(wahl, connectivity=8)  # kleine Flecken weg → ruhige Ketten
    klein = np.isin(lab_, [i for i in range(1, nk) if st_[i, 4] < (7 * S) ** 2])
    wahl = (wahl.astype(bool) & ~klein).astype(np.float32)
    fl, wert, brandlinie = pyramiden(F, wahl, 5.2, 51)
    stueck = cv2.dilate(fl, np.ones((max(1, int(0.25 * S)) * 2 + 1,) * 2, np.uint8))
    stueck = np.clip(cv2.GaussianBlur(stueck, (0, 0), 0.25 * S) * 1.6 - 0.3, 0, 1) * land_hart
    H += 1.6 * stueck
    # ---- Dekoration: Rahmen, Titelschild, Kompass, Wappen (erhabene Stücke), Meeresnamen (eingraviert)
    deko = dekoration(F, n + 7.0)
    for t_ in deko:
        if t_['hoehe'] is None:
            H -= 0.35 * t_['maske']                                        # Gravur: flache Vertiefung
        else:
            H = np.maximum(H, t_['hoehe'] * t_['maske'] + H * (1 - t_['maske']))
    # ---- Albedo (Holzfarben vor dem Licht)
    gr = maserung(ax, ay, 41)
    flecken = fbm(ax * 0.08, ay * 0.08, 3, 42)
    beize = BEIZE * (0.9 + 0.12 * gr + 0.1 * (flecken - 0.5))[..., None]
    tiefe = np.clip(H / (n + 5.0), 0, 1)                                  # tiefere Lagen bekommen weniger Licht
    beize *= (0.74 + 0.3 * tiefe)[..., None]
    grund =np.clip(1 - H / 0.6, 0, 1) * np.clip((1.25 - r) / 0.2, 0, 1)   # rote Grundplatte unter dem Mahlstrom
    beize = mische(beize, ROT * (0.9 + 0.15 * gr)[..., None], grund)
    birke = BIRKE * (0.94 + 0.08 * gr)[..., None]
    bild = mische(beize, birke, land_hart * (1 - binnen))
    bergholz = birke * np.array((0.95, 0.91, 0.86), np.float32)           # Lichtflanke: helles Holz
    flanke = BRAND * 1.7                                                  # Schattenflanke: eingebrannt, mittelbraun
    gravur = mische(mische(flanke, bergholz, wert), birke * 0.88, 1 - fl)  # zwischen den Gipfeln: Holz des Stücks
    bild = mische(bild, gravur, stueck)
    bild = mische(bild, BRAND, brandlinie * stueck * 0.85)
    grenze = linie(F['grenze'], max(1.0, 0.15 * S)) * land_hart * (1 - stueck)
    bild = mische(bild, BRAND, grenze * 0.75)
    for t_ in deko:
        if t_['farbe'] is not None:
            farbe = t_['farbe'] if t_['farbe'].ndim == 3 else t_['farbe'] * (0.94 + 0.08 * gr)[..., None]
            bild = mische(bild, farbe, t_['maske'])
        if t_['gravur'] is not None:
            bild = mische(bild, t_.get('gfarbe', BRAND), t_['gravur'] * 0.9)
    # ---- Licht
    sch = cv2.GaussianBlur(schlagschatten(H, S, schatten_az), (0, 0), 0.35 * S)
    ao = spaltenschatten(H, S)
    gy, gx = np.gradient(cv2.GaussianBlur(H, (0, 0), 0.12 * S))
    stufe = np.hypot(gx, gy) * S
    # verkohlte Schnittkante (sichtbar als dunkler Saum), Lichtsaum an Kanten, die zum Licht zeigen
    zum_licht = np.clip(-(gx * LICHT_ZU[0] + gy * LICHT_ZU[1]) * S, 0, None)
    licht = 1 - sch * schatten - ao * 0.55
    bild *= np.clip(licht, 0.08, 1)[..., None]
    weg_vom_licht = np.clip((gx * LICHT_ZU[0] + gy * LICHT_ZU[1]) * S, 0, None)   # Kanten auf der Schattenseite
    bild = mische(bild, BRAND * 0.6, np.clip(weg_vom_licht * 0.3 + stufe * 0.08, 0, 1) * 0.5)
    bild = mische(bild, np.array((255, 250, 238), np.float32), np.clip(zum_licht * 0.25, 0, 1) * 0.35)
    return bild


# ---------------------------------------------------------------- Musterkachel
def beschrifte(bild, S, ox, oy):
    """Nur für die Musterkachel: Zonennamen eingebrannt (auf der Seite kommt die Schrift später als HTML darüber)."""
    import json
    t = open(os.path.join(PROJ, 'docs', 'daten', 'orte.js'), encoding='utf-8').read()
    O = json.loads(t[t.index('=') + 1:t.rindex(';')])
    schrift = ImageFont.truetype(os.path.join(PROJ, 'docs', 'schriften', 'UncialAntiqua-Regular.ttf'), int(2.6 * S))
    d = ImageDraw.Draw(bild)
    for z in O['zonen']:
        x, y = z['label'][0] * S - ox, z['label'][1] * S - oy
        if 0 < x < bild.width and 0 < y < bild.height:
            n = z['name'].upper()                                        # eingraviert: dunkle Rille, Lichtkante unten links
            d.text((x - 1, y + 1), n, font=schrift, fill=(248, 240, 222), anchor='mm')
            d.text((x, y), n, font=schrift, fill=(52, 34, 22), anchor='mm')


def muster(ziel, S=8, kacheln=((5, 4), (6, 4), (5, 5), (6, 5)), varianten='ab'):
    R = int(RAND_AZ * S)
    sps = sorted({k[0] for k in kacheln}); zes = sorted({k[1] for k in kacheln})
    felder_ = {k: felder(S, k[0], k[1], R) for k in kacheln}
    os.makedirs(ziel, exist_ok=True)
    pfade = []
    for v in varianten:
        gesamt = Image.new('RGB', (KW * len(sps), KH * len(zes)))
        for k, F in felder_.items():
            b = holzkarte(F, **VARIANTEN[v])[R:R + KH, R:R + KW]
            gesamt.paste(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)), ((k[0] - sps[0]) * KW, (k[1] - zes[0]) * KH))
        beschrifte(gesamt, S, sps[0] * KW, zes[0] * KH)
        p = os.path.join(ziel, f'holzkarte_muster_{v}.jpg'); gesamt.save(p, quality=92); pfade.append(p)
        print('Variante', v, '->', p, flush=True)
    return pfade


def _kachel(args):
    S, sp, ze, v = args
    R = int(RAND_AZ * S)
    b = holzkarte(felder(S, sp, ze, R), **VARIANTEN[v])[R:R + KH, R:R + KW]
    return sp, ze, np.clip(b, 0, 255).astype(np.uint8)


def uebersicht(ziel, S=4, v='b', prozesse=8):
    """Ganze Karte in Stufe S (S x S Kacheln) als ein Bild – zum Beurteilen der Gesamtwirkung."""
    from multiprocessing import Pool
    gesamt = Image.new('RGB', (KW * S, KH * S))
    with Pool(prozesse) as p:
        for sp, ze, b in p.imap_unordered(_kachel, [(S, sp, ze, v) for ze in range(S) for sp in range(S)]):
            gesamt.paste(Image.fromarray(b), (sp * KW, ze * KH))
    os.makedirs(ziel, exist_ok=True)
    p = os.path.join(ziel, f'holzkarte_gesamt_{v}.jpg'); gesamt.save(p, quality=90)
    print('Übersicht ->', p, flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'gesamt':
        uebersicht(sys.argv[2] if len(sys.argv) > 2 else os.path.join(PROJ, 'docs', 'muster'),
                   S=int(sys.argv[3]) if len(sys.argv) > 3 else 4, v=sys.argv[4] if len(sys.argv) > 4 else 'b')
    if len(sys.argv) > 1 and sys.argv[1] == 'muster':
        muster(sys.argv[2] if len(sys.argv) > 2 else os.path.join(PROJ, 'docs', 'muster'),
               varianten=sys.argv[3] if len(sys.argv) > 3 else 'ab')
