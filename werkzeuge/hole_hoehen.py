"""Exportiert die Geländehöhen der Kontinente aus dem lokalen Forever-Client.

Weg: WDT (Chunk MAID, 1. FileDataID je Kachel = Root-ADT) → ADT → 256 MCNK-Chunks → MCVT (145 Höhen; davon das
äußere 9x9-Raster) + Chunk-Grundhöhe. Ergebnis je Karte: daten/abgeleitet/hoehe_<MapID>.npz mit
  h      float32-Raster, 128 Werte je ADT-Kachel (4,17 m Abstand), NaN = keine Kachel
  gebiet uint32-Raster der AreaTable-IDs je Chunk (16 je ADT-Kachel, 33,3 m)
  pegel  float32-Raster Wasserspiegel je Zelle (MH2O, 128 je Kachel, zwischen den Höhenpunkten), NaN = kein Wasser
  zeile0, spalte0  Lage des Rasters im 64x64-Kachelraster (in Rasterpunkten)
Rasterpunkt (zeile, spalte): Welt-X = (32*128 - zeile) * T/128, Welt-Y = (32*128 - spalte) * T/128, T = 533,33.
Aufruf: python werkzeuge/hole_hoehen.py [MapID ...]   (Standard: 0 1 2991)
"""
import csv, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casc_lokal import Casc
from hole_minimap import chunks

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
N = 128   # Rasterpunkte je Kachel (16 Chunks x 8)


def kachel_hoehen(adt):
    """ADT-Bytes → ((129 x 129)-Höhenraster, (16 x 16)-Gebiets-IDs) der Kachel."""
    h = np.full((N + 1, N + 1), np.nan, np.float32)
    gebiet = np.zeros((16, 16), np.uint32)
    pegel = np.full((N, N), np.nan, np.float32)        # Wasserspiegel je Zelle (zwischen den Höhenpunkten)
    for name, d in chunks(adt):
        if name == 'MH2O':
            for i in range(256):
                oi, anzahl, _ = struct.unpack_from('<3I', d, i * 12)
                cy, cx = divmod(i, 16)
                for j in range(anzahl):
                    _, _, mn, mx, xo, yo, bw, bh, oe, _ = struct.unpack_from('<HHffBBBBII', d, oi + j * 24)
                    da = np.ones((bh, bw), bool)
                    if oe:
                        bits = np.unpackbits(np.frombuffer(d, np.uint8, (bw * bh + 7) // 8, oe), bitorder='little')[:bw * bh]
                        da = bits.reshape(bh, bw).astype(bool)
                    blk = pegel[cy * 8 + yo:cy * 8 + yo + bh, cx * 8 + xo:cx * 8 + xo + bw]
                    blk[da] = np.fmax(blk[da], mn if mx - mn > 0.5 else mx)   # Flüsse mit Gefälle: unterer Pegel (vorsichtig)
            continue
        if name != 'MCNK':
            continue
        ix, iy = struct.unpack_from('<2I', d, 4)
        z0 = struct.unpack_from('<f', d, 104 + 8)[0]
        gebiet[iy, ix] = struct.unpack_from('<I', d, 0x34)[0]
        for sn, sd in chunks(d[128:]):
            if sn == 'MCVT':
                v = np.frombuffer(sd, '<f4', 145)
                aussen = np.stack([v[r * 17:r * 17 + 9] for r in range(9)]) + z0
                h[iy * 8:iy * 8 + 9, ix * 8:ix * 8 + 9] = aussen
                break
    return h, gebiet, pegel


def main():
    karten = [int(a) for a in sys.argv[1:]] or [0, 1, 2991]
    wdts = {int(r['ID']): int(r['WdtFileDataID']) for r in csv.DictReader(open(os.path.join(PROJ, 'daten', 'roh', 'db2', 'Map.csv'), encoding='utf-8'))}
    c = Casc()
    for m in karten:
        maid = next(d for n, d in chunks(c.lese(wdts[m])) if n == 'MAID')
        belegt = [(i % 64, i // 64, struct.unpack_from('<I', maid, i * 32)[0]) for i in range(4096)]
        belegt = [(x, y, f) for x, y, f in belegt if f]
        xs = [x for x, _, _ in belegt]; ys = [y for _, y, _ in belegt]
        x0, y0 = min(xs), min(ys)
        h = np.full(((max(ys) - y0 + 1) * N + 1, (max(xs) - x0 + 1) * N + 1), np.nan, np.float32)
        gb = np.zeros(((max(ys) - y0 + 1) * 16, (max(xs) - x0 + 1) * 16), np.uint32)
        wa = np.full(((max(ys) - y0 + 1) * N, (max(xs) - x0 + 1) * N), np.nan, np.float32)
        for x, y, f in belegt:
            daten = c.lese(f)
            if not daten:
                continue
            k, g, pg = kachel_hoehen(daten)
            wa[(y - y0) * N:(y - y0 + 1) * N, (x - x0) * N:(x - x0 + 1) * N] = pg
            gb[(y - y0) * 16:(y - y0 + 1) * 16, (x - x0) * 16:(x - x0 + 1) * 16] = g
            ziel = h[(y - y0) * N:(y - y0) * N + N + 1, (x - x0) * N:(x - x0) * N + N + 1]
            np.copyto(ziel, k, where=~np.isnan(k))
        pfad = os.path.join(PROJ, 'daten', 'abgeleitet', f'hoehe_{m}.npz')
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        np.savez_compressed(pfad, h=h, gebiet=gb, pegel=wa, zeile0=y0 * N, spalte0=x0 * N)
        print(f'Karte {m}: {len(belegt)} Kacheln, Raster {h.shape}, Höhe {np.nanmin(h):.0f} … {np.nanmax(h):.0f}')


if __name__ == '__main__':
    main()
