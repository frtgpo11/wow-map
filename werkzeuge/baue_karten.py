"""Baut die Kartenbilder und ihre Lage für die Seite.

Ergebnis:
  docs/karten/azeroth.webp, k_<UiMapID>.webp (Kontinente), z_<UiMapID>.webp (Zonen, freigestellt)
  docs/daten/karten.js  -> window.KARTEN = {...}  (Lage in Azeroth-Pixeln, 1002 x 668)

Koordinaten: Weltposition (MapID, X, Y) -> Azeroth-Pixel über die UiMapAssignment-Einträge
der Azeroth-Karte (UiMap 947) je Kontinent-MapID.
"""
import csv, os, json, sys
from PIL import Image, ImageFilter, ImageChops

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from setze_karte import setze, rows  # noqa: E402

PROJ = os.path.join(HIER, '..')
OUT = os.path.join(PROJ, 'docs', 'karten')
DATEN = os.path.join(PROJ, 'docs', 'daten')
os.makedirs(OUT, exist_ok=True)
os.makedirs(DATEN, exist_ok=True)

W, H = 1002, 668  # nutzbare Fläche einer Weltkarten-Textur
AZEROTH = '947'
KONTINENTE = {'1414': '1', '1415': '0'}  # UiMapID -> MapID
STAEDTE = {'1453', '1454', '1455', '1456', '1457', '1458'}
# Insel Zephras liegt auf eigener Weltkarte (MapID 2991) und hat keine Lage auf der Azeroth-Karte.
# Schematisch im Meer westlich von Lordaeron platziert (Boot ab Alteracgebirge), Maßstab wie Östl. Königreiche.
SCHEMATISCH = {'2521': (585.0, 215.0)}  # UiMapID -> Mittelpunkt in Azeroth-Pixeln


def f(r, k):
    return float(r[k])


uimaps = {r['ID']: r for r in rows('UiMap')}
assign = rows('UiMapAssignment')
az = {r['MapID']: r for r in assign if r['UiMapID'] == AZEROTH}


def welt_zu_az(mapid, x, y):
    """Weltkoordinate -> Azeroth-Pixel (oder None, wenn Kontinent nicht auf Azeroth-Karte)."""
    a = az.get(str(mapid))
    if not a:
        return None
    xmin, ymin, xmax, ymax = f(a, 'Region_0'), f(a, 'Region_1'), f(a, 'Region_3'), f(a, 'Region_4')
    u = f(a, 'UiMin_0') + (ymax - y) / (ymax - ymin) * (f(a, 'UiMax_0') - f(a, 'UiMin_0'))
    v = f(a, 'UiMin_1') + (xmax - x) / (xmax - xmin) * (f(a, 'UiMax_1') - f(a, 'UiMin_1'))
    return u * W, v * H


def rechteck(uimap):
    """Lage einer UiMap in Azeroth-Pixeln: [links, oben, breite, hoehe]."""
    a = next(r for r in assign if r['UiMapID'] == uimap)
    m = a['MapID']
    if uimap in SCHEMATISCH:
        ek = az['0']  # Maßstab der Östlichen Königreiche
        sx = (f(ek, 'UiMax_0') - f(ek, 'UiMin_0')) * W / (f(ek, 'Region_4') - f(ek, 'Region_1'))
        sy = (f(ek, 'UiMax_1') - f(ek, 'UiMin_1')) * H / (f(ek, 'Region_3') - f(ek, 'Region_0'))
        w = (f(a, 'Region_4') - f(a, 'Region_1')) * sx
        h = (f(a, 'Region_3') - f(a, 'Region_0')) * sy
        cx, cy = SCHEMATISCH[uimap]
        return [round(cx - w / 2, 3), round(cy - h / 2, 3), round(w, 3), round(h, 3)]
    x1, y1 = welt_zu_az(m, f(a, 'Region_3'), f(a, 'Region_4'))  # oben links (max X, max Y)
    x2, y2 = welt_zu_az(m, f(a, 'Region_0'), f(a, 'Region_1'))  # unten rechts
    return [round(x1, 3), round(y1, 3), round(x2 - x1, 3), round(y2 - y1, 3)]


def art_von(uimap):
    for r in rows('UiMapXMapArt'):
        if r['UiMapID'] == uimap:
            return r['UiMapArtID']


def overlay_maske(uimap, groesse):
    """Zonenform: Pixel, an denen ein Entdeckt-Overlay sichtbar ist UND sich vom Grundbild unterscheidet.
    (Neue Forever-Zonen haben rechteckige, voll deckende Overlays – der Vergleich schneidet sie zu.)"""
    art = art_von(uimap)
    ot = rows('WorldMapOverlayTile')
    basis = setze(uimap, overlays=False).convert('RGB')
    maske = Image.new('L', groesse, 0)
    n = 0
    for o in rows('WorldMapOverlay'):
        if o['UiMapArtID'] != art:
            continue
        for p in ot:
            if p['WorldMapOverlayID'] != o['ID'] or p['LayerIndex'] != '0':
                continue
            t = Image.open(os.path.join(PROJ, 'daten', 'roh', 'kacheln', p['FileDataID'] + '.png')).convert('RGBA')
            pos = (int(o['OffsetX']) + int(p['ColIndex']) * 256, int(o['OffsetY']) + int(p['RowIndex']) * 256)
            ebene = Image.new('RGBA', groesse, (0, 0, 0, 0))
            ebene.paste(t, pos)
            sichtbar = ebene.getchannel('A').point(lambda v: 255 if v > 40 else 0)
            diff = ImageChops.difference(ebene.convert('RGB'), basis).convert('L').point(lambda v: 255 if v > 14 else 0)
            maske = ImageChops.lighter(maske, ImageChops.multiply(sichtbar, diff))
            n += 1
    if n == 0:
        return None
    # Löcher schließen, leicht erweitern, weiche Kante
    maske = maske.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(11))
    maske = maske.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4))
    return maske


def speichere(im, name):
    im.save(os.path.join(OUT, name), 'WEBP', quality=88, method=6)


def main():
    karten = {'basis': {'breite': W, 'hoehe': H, 'bild': 'karten/azeroth.webp'}, 'kontinente': [], 'zonen': [], 'staedte': []}
    speichere(setze(AZEROTH).crop((0, 0, W, H)), 'azeroth.webp')
    zonenmasken = {}
    for uid, u in uimaps.items():
        if u['Type'] != '3' or (u['ParentUiMapID'] not in KONTINENTE and uid not in SCHEMATISCH) or u['System'] != '0':
            continue
        if not art_von(uid):
            continue
        im = setze(uid).crop((0, 0, W, H))
        eintrag = {'id': int(uid), 'name': u['Name_lang'], 'kontinent': int(u['ParentUiMapID']), 'rect': rechteck(uid)}
        if uid in SCHEMATISCH:
            eintrag['schematisch'] = True
        if uid in STAEDTE:
            speichere(im.convert('RGB'), f's_{uid}.webp')
            eintrag['bild'] = f'karten/s_{uid}.webp'
            karten['staedte'].append(eintrag)
            continue
        m = overlay_maske(uid, im.size)
        if m is None:
            print('keine Overlays:', uid, u['Name_lang'])
            m = Image.new('L', im.size, 255)
            eintrag['ohneMaske'] = True
        im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
        zonenmasken[uid] = (m, eintrag['rect'], u['ParentUiMapID'])
        speichere(im, f'z_{uid}.webp')
        eintrag['bild'] = f'karten/z_{uid}.webp'
        karten['zonen'].append(eintrag)
    for k in KONTINENTE:
        kr = rechteck(k)
        km = Image.new('L', (W, H), 0)
        for m, r, parent in zonenmasken.values():
            if parent != k:
                continue
            sx, sy = W / kr[2], H / kr[3]
            gr = (max(1, round(r[2] * sx)), max(1, round(r[3] * sy)))
            km.paste(255, (round((r[0] - kr[0]) * sx), round((r[1] - kr[1]) * sy)), m.resize(gr))
        km = km.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5))
        im = setze(k).crop((0, 0, W, H))
        im.putalpha(km)
        speichere(im, f'k_{k}.webp')
        karten['kontinente'].append({'id': int(k), 'name': uimaps[k]['Name_lang'], 'bild': f'karten/k_{k}.webp', 'rect': kr})
    # große Zonen zuerst zeichnen, damit kleine/klassische Zonen obenauf liegen
    karten['zonen'].sort(key=lambda z: -z['rect'][2] * z['rect'][3])
    with open(os.path.join(DATEN, 'karten.js'), 'w', encoding='utf-8') as fh:
        fh.write('// automatisch erzeugt von werkzeuge/baue_karten.py – nicht von Hand ändern\n')
        fh.write('window.KARTEN = ' + json.dumps(karten, ensure_ascii=False, indent=1) + ';\n')
    print(len(karten['zonen']), 'Zonen,', len(karten['staedte']), 'Städte')


if __name__ == '__main__':
    main()
