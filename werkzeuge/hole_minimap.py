"""Exportiert die Minimap-Kacheln (Gelände-Draufsicht) der Kontinente aus dem lokalen Forever-Client.

Weg: Map.csv (WdtFileDataID) → WDT-Datei → Chunk MAID (je ADT-Kachel 8 FileDataIDs, die 8. ist die Minimap-Textur)
→ BLP → PNG unter daten/roh/minimap/<MapID>/<x>_<y>.png  (x = Spalte, y = Zeile im 64x64-Raster).
Grundlage für das Design „Gemälde“. Aufruf: python werkzeuge/hole_minimap.py [MapID ...]   (Standard: 0 1)
"""
import csv, io, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from casc_lokal import Casc

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
ZIEL = os.path.join(PROJ, 'daten', 'roh', 'minimap')


def chunks(buf):
    i = 0
    while i + 8 <= len(buf):
        name = buf[i:i + 4][::-1].decode('ascii', 'replace')
        groesse = struct.unpack_from('<I', buf, i + 4)[0]
        yield name, buf[i + 8:i + 8 + groesse]
        i += 8 + groesse


def main():
    karten = [int(a) for a in sys.argv[1:]] or [0, 1]
    wdts = {int(r['ID']): int(r['WdtFileDataID']) for r in csv.DictReader(open(os.path.join(PROJ, 'daten', 'roh', 'db2', 'Map.csv'), encoding='utf-8'))}
    c = Casc()
    for m in karten:
        wdt = c.lese(wdts[m])
        maid = next(d for n, d in chunks(wdt) if n == 'MAID')
        ordner = os.path.join(ZIEL, str(m)); os.makedirs(ordner, exist_ok=True)
        n = 0
        for i in range(64 * 64):
            fid = struct.unpack_from('<8I', maid, i * 32)[7]
            if not fid:
                continue
            y, x = divmod(i, 64)          # MAID ist zeilenweise: Index = y*64 + x
            daten = c.lese(fid)
            if not daten:
                continue
            Image.open(io.BytesIO(daten)).convert('RGB').save(os.path.join(ordner, f'{x}_{y}.png'))
            n += 1
        print(f'Karte {m}: {n} Minimap-Kacheln')


if __name__ == '__main__':
    main()
