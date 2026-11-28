"""Exportiert alle Weltkarten-Kacheln (UiMapArtTile + WorldMapOverlayTile) des Forever-Builds
aus dem lokalen Client (deutsche Variante) nach daten/roh/kacheln/<FileDataID>.png.
Aufruf: python hole_kacheln.py [UiMapID ...]   (ohne Argumente: alle Karten)"""
import csv, os, sys, io
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casc_lokal import Casc
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'daten', 'roh')
DB = os.path.join(ROOT, 'db2'); OUT = os.path.join(ROOT, 'kacheln'); os.makedirs(OUT, exist_ok=True)
def rows(t): return list(csv.DictReader(open(os.path.join(DB, t + '.csv'), encoding='utf-8')))
def fdids_for(uimaps):
    arts = {r['UiMapArtID'] for r in rows('UiMapXMapArt') if not uimaps or r['UiMapID'] in uimaps}
    ids = {r['FileDataID'] for r in rows('UiMapArtTile') if r['UiMapArtID'] in arts}
    ovl = {r['ID'] for r in rows('WorldMapOverlay') if r['UiMapArtID'] in arts}
    ids |= {r['FileDataID'] for r in rows('WorldMapOverlayTile') if r['WorldMapOverlayID'] in ovl}
    return sorted(i for i in ids if i != '0')
if __name__ == '__main__':
    ids = fdids_for(set(sys.argv[1:]))
    c = Casc(); ok = fehlt = 0
    for fid in ids:
        dst = os.path.join(OUT, fid + '.png')
        if os.path.exists(dst): continue
        d = c.lese(fid)
        if d is None: print('fehlt', fid); fehlt += 1; continue
        Image.open(io.BytesIO(d)).save(dst); ok += 1
    print(len(ids), 'Kacheln,', ok, 'neu,', fehlt, 'fehlen')
