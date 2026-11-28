"""Setzt die Kacheln einer UiMap zu einem Bild zusammen (Basis + optional alle Overlays).
Aufruf: python setze_karte.py <UiMapID> <ziel.png> [--ohne-overlays]"""
import csv, os, sys
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..', 'daten', 'roh')
DB = os.path.join(ROOT, 'db2'); K = os.path.join(ROOT, 'kacheln')
def rows(t): return list(csv.DictReader(open(os.path.join(DB, t + '.csv'), encoding='utf-8')))
def art_of(uimap):
    return [r['UiMapArtID'] for r in rows('UiMapXMapArt') if r['UiMapID'] == str(uimap)][0]
def setze(uimap, overlays=True):
    art = art_of(uimap)
    tiles = [r for r in rows('UiMapArtTile') if r['UiMapArtID'] == art and r['LayerIndex'] == '0']
    imgs = {(int(r['RowIndex']), int(r['ColIndex'])): Image.open(os.path.join(K, r['FileDataID'] + '.png')).convert('RGBA') for r in tiles}
    tw, th = next(iter(imgs.values())).size
    nr = max(r for r, c in imgs) + 1; nc = max(c for r, c in imgs) + 1
    im = Image.new('RGBA', (nc * tw, nr * th))
    for (r, c), t in imgs.items(): im.paste(t, (c * tw, r * th))
    if overlays:
        ot = rows('WorldMapOverlayTile')
        for o in rows('WorldMapOverlay'):
            if o['UiMapArtID'] != art: continue
            parts = [r for r in ot if r['WorldMapOverlayID'] == o['ID'] and r['LayerIndex'] == '0']
            for p in parts:
                t = Image.open(os.path.join(K, p['FileDataID'] + '.png')).convert('RGBA')
                im.alpha_composite(t, (int(o['OffsetX']) + int(p['ColIndex']) * 256, int(o['OffsetY']) + int(p['RowIndex']) * 256))
    return im
if __name__ == '__main__':
    setze(sys.argv[1], '--ohne-overlays' not in sys.argv).save(sys.argv[2])
