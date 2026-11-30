"""Design „Holzkarte (Foto)“ – NUR PRIVAT. Gekauftes Kunstwerk, darf nicht veröffentlicht werden.

Eingabe: daten/privat/holzfoto_gerade.jpg (entzerrtes, spiegelfreies Foto, 5200 x 4000; siehe baue_holzfoto_stapel.py
und die Entzerrung in werkzeuge/README-Abschnitt im Projekt-README).
Die Holzkarte ist künstlerisch frei gezeichnet. Damit unsere Marker passen, wird sie per Thin-Plate-Spline über
Ankerpunkte (gleicher Ort auf Holzkarte ↔ Spielposition aus docs/daten/orte.js) auf den Azeroth-Kartenraum verformt.
Ausgabe (alles in .gitignore): docs/karten/design_holzfoto.webp + docs/karten/design_holzfoto/<s>_<z>.webp
Aufruf: python werkzeuge/baue_holzfoto.py [S]   (Standard 6 – das Foto gibt nicht mehr her)
"""
import os, sys
import numpy as np
import cv2

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
S = int(sys.argv[1]) if len(sys.argv) > 1 else 6
W, H = 1002, 668
KACHELN = 8
UEBERSICHT = (3006, 2004)

# (Holzkarte x, y im 5200x4000-Foto) → (Azeroth x, y)
ANKER = [
    # Kalimdor
    ((625, 950), (141.0, 110.3)),     # Teldrassil / Darnassus
    ((1127, 1212), (299.7, 179.0)),   # Everlook
    ((697, 1602), (202.0, 269.0)),    # Astranaar
    ((1069, 1712), (292.6, 290.7)),   # Orgrimmar
    ((1175, 1950), (278.0, 351.0)),   # Ratchet
    ((619, 1956), (194.5, 357.8)),    # Donnerfels
    ((950, 2169), (258.3, 401.3)),    # Brackenwall
    ((1069, 2187), (295.0, 415.0)),   # Theramore
    ((919, 2650), (278.5, 490.0)),    # Gadgetzan
    ((562, 2831), (160.4, 512.0)),    # Ahn'Qiraj
    ((887, 3040), (257.0, 546.2)),    # Uldum
    ((300, 2330), (121.0, 429.0)),    # Feathermoon
    # Östliche Königreiche
    ((4156, 1381), (722.1, 186.9)),   # Unterstadt / Ruinen von Lordaeron
    ((4712, 1219), (850.0, 170.5)),   # Kapelle des hoffnungsvollen Lichts
    ((4487, 1419), (777.5, 216.0)),   # Aerie Peak
    ((4375, 1831), (749.0, 305.5)),   # Hafen von Menethil
    ((4325, 2019), (755.8, 330.2)),   # Eisenschmiede
    ((4487, 1975), (797.0, 342.5)),   # Thelsamar
    ((4262, 2069), (741.8, 347.1)),   # Kharanos
    ((4137, 2069), (717.4, 338.1)),   # Gnomeregan
    ((4381, 2156), (755.6, 387.1)),   # Der Schwarzfels
    ((4456, 2375), (780.3, 428.7)),   # Seenhain
    ((4194, 2444), (729.5, 434.4)),   # Goldhain
    ((4094, 2481), (711.8, 414.1)),   # Sturmwind
    ((4337, 2487), (757.2, 458.7)),   # Dunkelhain
    ((4412, 2737), (758.3, 489.0)),   # Zul'Gurub
    ((4181, 2894), (720.0, 544.3)),   # Booty Bay
    # Meer und Rahmen (hält Mahlstrom und Ränder an ihrem Platz)
    ((2440, 1950), (500.0, 335.0)),   # Mahlstrom
    ((0, 0), (0, 0)), ((5200, 0), (W, 0)), ((0, 4000), (0, H)), ((5200, 4000), (W, H)),
]
# Rand: alle Achtel, damit der Rahmen gerade bleibt
for i in range(1, 8):
    ANKER += [((5200 * i / 8, 0), (W * i / 8, 0)), ((5200 * i / 8, 4000), (W * i / 8, H)),
              ((0, 4000 * i / 8), (0, H * i / 8)), ((5200, 4000 * i / 8), (W, H * i / 8))]


def tps(quelle, ziel, glatt=0.0):
    """Thin-Plate-Spline quelle → ziel (je n x 2). Gibt Funktion f(punkte m x 2) → m x 2 zurück."""
    q = np.asarray(quelle, np.float64); z = np.asarray(ziel, np.float64); n = len(q)
    U = lambda r2: np.where(r2 > 0, r2 * np.log(r2 + 1e-12), 0.0)
    K = U(((q[:, None, :] - q[None, :, :]) ** 2).sum(-1)) + glatt * np.eye(n)
    P = np.hstack([np.ones((n, 1)), q])
    L = np.zeros((n + 3, n + 3)); L[:n, :n] = K; L[:n, n:] = P; L[n:, :n] = P.T
    Y = np.zeros((n + 3, 2)); Y[:n] = z
    par = np.linalg.solve(L, Y)
    w, a = par[:n], par[n:]
    def f(p):
        p = np.asarray(p, np.float64)
        Kp = U(((p[:, None, :] - q[None, :, :]) ** 2).sum(-1))
        return Kp @ w + a[0] + p @ a[1:]
    return f


def main():
    foto = cv2.imread(os.path.join(PROJ, 'daten', 'privat', 'holzfoto_gerade.jpg'))
    # Rückwärts-Abbildung: für jeden Ausgabepixel (Azeroth) die Stelle im Foto
    f = tps([a for _, a in ANKER], [h for h, _ in ANKER], glatt=0.5)
    raster = 16
    gx, gy = np.meshgrid(np.arange(0, W * S + raster, raster), np.arange(0, H * S + raster, raster))
    pts = np.stack([gx.ravel() / S, gy.ravel() / S], 1)
    abb = np.vstack([f(pts[i:i + 20000]) for i in range(0, len(pts), 20000)]).reshape(gx.shape + (2,)).astype(np.float32)
    mx = cv2.resize(abb[..., 0], (W * S + raster, H * S + raster), interpolation=cv2.INTER_LINEAR)[:H * S, :W * S]
    my = cv2.resize(abb[..., 1], (W * S + raster, H * S + raster), interpolation=cv2.INTER_LINEAR)[:H * S, :W * S]
    bild = cv2.remap(foto, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # Kontrolle: Restfehler an den Ankern
    fehler = [np.hypot(*(f(np.array([a]))[0] - np.array(h))) for h, a in ANKER]
    print('Ankerfehler im Foto (px): max', round(max(fehler), 1))
    rgb = cv2.cvtColor(bild, cv2.COLOR_BGR2RGB)
    from PIL import Image
    im = Image.fromarray(rgb)
    im.resize(UEBERSICHT, Image.LANCZOS).save(os.path.join(PROJ, 'docs', 'karten', 'design_holzfoto.webp'), 'WEBP', quality=88, method=6)
    ordner = os.path.join(PROJ, 'docs', 'karten', 'design_holzfoto', '8'); os.makedirs(ordner, exist_ok=True)   # Raster 8 x 8
    kw, kh = W * S // KACHELN, H * S // KACHELN
    for z in range(KACHELN):
        for s in range(KACHELN):
            im.crop((s * kw, z * kh, (s + 1) * kw, (z + 1) * kh)).save(os.path.join(ordner, f'{s}_{z}.webp'), 'WEBP', quality=85, method=6)
    print('fertig')


if __name__ == '__main__':
    main()
