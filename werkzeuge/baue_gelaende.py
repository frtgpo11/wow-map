"""Setzt die Minimap-Kacheln (werkzeuge/hole_minimap.py) im Azeroth-Kartenraum zusammen.

Ergebnis: daten/abgeleitet/gelaende_S<S>.png – RGBA, 1002*S x 668*S, Alpha = Fläche mit Minimap-Kachel.
Umrechnung Welt → Karte wie in baue_daten.py über UiMapAssignment (UiMap 947 = Azeroth). Eine ADT-Kachel ist
533,33 Meter groß; Kachel (x, y) beginnt bei Welt-Y = (32 - x) * T und Welt-X = (32 - y) * T.
Aufruf: python werkzeuge/baue_gelaende.py [S]   (Standard 8)
"""
import csv, json, os, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
S = int(sys.argv[1]) if len(sys.argv) > 1 else 8
W, H = 1002, 668
T = 1600 / 3


def main():
    zuw = list(csv.DictReader(open(os.path.join(PROJ, 'daten', 'roh', 'db2', 'UiMapAssignment.csv'), encoding='utf-8')))
    az = {r['MapID']: r for r in zuw if r['UiMapID'] == '947'}
    ks = open(os.path.join(PROJ, 'docs', 'daten', 'karten.js'), encoding='utf-8').read()
    rects = {str(z['id']): z['rect'] for z in json.loads(ks[ks.index('=') + 1:ks.rindex(';')])['zonen']}
    # Karten mit eigener Welt (z. B. Insel Zephras): über ihre Zonenkarte an die schematische Stelle der Zone setzen
    eigene = {'2991': '2521'}
    bild = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    for m in ('0', '1') + tuple(eigene):
        if m in eigene:
            a = {k: float(v) for k, v in next(r for r in zuw if r['UiMapID'] == eigene[m] and r['MapID'] == m).items() if k.startswith(('Ui', 'Region'))}
            rx, ry, rw, rh = rects[eigene[m]]
        else:
            a = {k: float(v) for k, v in az[m].items() if k.startswith(('Ui', 'Region'))}
            rx, ry, rw, rh = 0, 0, W, H
        u = lambda wy, a=a, rx=rx, rw=rw: (rx + (a['UiMin_0'] + (a['Region_4'] - wy) / (a['Region_4'] - a['Region_1']) * (a['UiMax_0'] - a['UiMin_0'])) * rw) * S
        v = lambda wx, a=a, ry=ry, rh=rh: (ry + (a['UiMin_1'] + (a['Region_3'] - wx) / (a['Region_3'] - a['Region_0']) * (a['UiMax_1'] - a['UiMin_1'])) * rh) * S
        ordner = os.path.join(PROJ, 'daten', 'roh', 'minimap', m)
        n = 0
        for datei in os.listdir(ordner):
            x, y = map(int, datei[:-4].split('_'))
            l, r = round(u((32 - x) * T)), round(u((32 - x - 1) * T))
            o, un = round(v((32 - y) * T)), round(v((32 - y - 1) * T))
            if r <= 0 or un <= 0 or l >= W * S or o >= H * S:
                continue
            kachel = Image.open(os.path.join(ordner, datei)).convert('RGBA').resize((r - l, un - o), Image.LANCZOS)
            bild.paste(kachel, (l, o))
            n += 1
        print(f'Karte {m}: {n} Kacheln, Kachelgröße {r - l} x {un - o} px')
    ziel = os.path.join(PROJ, 'daten', 'abgeleitet', f'gelaende_S{S}.png')
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    bild.save(ziel)
    bild.convert('RGB').resize((W * 2, H * 2), Image.LANCZOS).save(os.path.join(PROJ, 'daten', 'abgeleitet', 'gelaende_vorschau.jpg'), quality=85)
    print('gespeichert:', ziel)


if __name__ == '__main__':
    main()
