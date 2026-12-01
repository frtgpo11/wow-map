"""Gemeinsame Geländefelder für die eigenen Kartendesigns – kachelweise in beliebiger Auflösung.

Eine Ausgabekachel ist (sp, ze) im Raster S x S; jede Kachel hat 1002 x 668 Pixel und deckt (1002/S) x (668/S)
Azeroth-Pixel ab. Für die Berechnung wird ein Rand R (Pixel) mitgenommen, damit Unschärfen/Abstände an den
Kachelgrenzen nahtlos sind.

felder(S, sp, ze, R) liefert ein dict (alle Arrays (h, w) mit h = 668 + 2R, w = 1002 + 2R):
  hoehe   float32 Geländehöhe in Metern (Meer/ohne Daten: -50)
  daten   bool    Pixel liegt auf einer ADT-Kachel
  land    float32 0..1 weiche Landmaske (aus der Minimap: Wasser ist dort fast schwarz)
  mini    uint8   Minimap-Farbe RGB
  zone    int32   AreaTable-ID der Zone (oberstes Gebiet), 0 = keine
  grenze  float32 Abstand zur nächsten Zonengrenze in Pixeln (für saubere, glatte Grenzlinien)
  px_m    float   Meter je Ausgabepixel
Quellen: daten/abgeleitet/hoehe_<map>.npz (hole_hoehen.py), daten/roh/minimap/<map>/ (hole_minimap.py),
Zonenbilder docs/karten/z_*.webp, Umrechnung über UiMapAssignment wie baue_daten.py.
"""
import csv, json, os
import numpy as np
import cv2

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
W, H = 1002, 668
KW, KH = 1002, 668          # Kachelgröße in Pixeln
T = 1600 / 3                # ADT-Kachel in Metern
N = 128                     # Höhenpunkte je ADT-Kachel
EIGENE = {'2991': '2521'}   # Karte mit eigener Welt → schematische Zone
# Nicht spielbare Gebiete (Entwickler-/geschlossene Bereiche), Gebiets-IDs der obersten Ebene; 0 = Chunk ohne Gebiet
AUSGESCHLOSSEN = [876, 17065, 16756, 408]   # GM-Insel, Gilneas, Ruinen von Gilneas, Gillijims Insel
# Chunks ohne Gebiet (ID 0) zählen nur, wenn sie im Ingame-Kartenbild einer Zone liegen

_cache = {}


def _lade():
    if _cache:
        return _cache
    zuw = list(csv.DictReader(open(os.path.join(PROJ, 'daten', 'roh', 'db2', 'UiMapAssignment.csv'), encoding='utf-8')))
    ks = open(os.path.join(PROJ, 'docs', 'daten', 'karten.js'), encoding='utf-8').read()
    K = json.loads(ks[ks.index('=') + 1:ks.rindex(';')])
    rects = {str(z['id']): z['rect'] for z in K['zonen']}
    karten = {}
    for m in ('0', '1') + tuple(EIGENE):
        if m in EIGENE:
            a = next(r for r in zuw if r['UiMapID'] == EIGENE[m] and r['MapID'] == m)
            rx, ry, rw, rh = rects[EIGENE[m]]
        else:
            a = next(r for r in zuw if r['UiMapID'] == '947' and r['MapID'] == m)
            rx, ry, rw, rh = 0, 0, W, H
        a = {k: float(v) for k, v in a.items() if k.startswith(('Ui', 'Region'))}
        # Azeroth-x = ax0 + ax1 * WeltY ; Azeroth-y = ay0 + ay1 * WeltX  (linear)
        ax1 = -(a['UiMax_0'] - a['UiMin_0']) / (a['Region_4'] - a['Region_1']) * rw
        ax0 = rx + (a['UiMin_0'] + a['Region_4'] / (a['Region_4'] - a['Region_1']) * (a['UiMax_0'] - a['UiMin_0'])) * rw
        ay1 = -(a['UiMax_1'] - a['UiMin_1']) / (a['Region_3'] - a['Region_0']) * rh
        ay0 = ry + (a['UiMin_1'] + a['Region_3'] / (a['Region_3'] - a['Region_0']) * (a['UiMax_1'] - a['UiMin_1'])) * rh
        d = np.load(os.path.join(PROJ, 'daten', 'abgeleitet', f'hoehe_{m}.npz'))
        h = d['h']; gueltig = ~np.isnan(h)
        # Wasserzellen: Pegel über dem tiefsten Eckpunkt der Zelle
        hn = np.where(gueltig, h, 1e6)
        ecke = np.minimum(np.minimum(hn[:-1, :-1], hn[1:, :-1]), np.minimum(hn[:-1, 1:], hn[1:, 1:]))
        pegel = d['pegel'][:ecke.shape[0], :ecke.shape[1]]
        wasser = (np.nan_to_num(pegel, nan=-1e6) > ecke + 0.05).astype(np.float32)
        # Am Rand der Geländedaten fehlt oft der Pegel der letzten Zellen → sonst haarfeiner „Landstreifen“ mitten im Meer
        # (Strich östlich von Winterquell). Zellen ohne Pegel nahe Datenrand und neben Wasser zählen als Wasser.
        k5 = np.ones((5, 5), np.uint8)
        ohne_pegel = np.isnan(pegel)
        am_rand = cv2.dilate((~gueltig[:ecke.shape[0], :ecke.shape[1]]).astype(np.uint8), k5) > 0
        neben_nass = cv2.dilate(wasser.astype(np.uint8), k5) > 0
        wasser[ohne_pegel & am_rand & neben_nass] = 1
        # Platzhalter-Gelände: völlig flach auf exakt 0 m und ohne Pegel (z. B. Streifen im Meer vor Azshara) → Meer
        hmax = np.maximum(np.maximum(np.abs(hn[:-1, :-1]), np.abs(hn[1:, :-1])), np.maximum(np.abs(hn[:-1, 1:]), np.abs(hn[1:, 1:])))
        wasser[ohne_pegel & (hmax < 0.01)] = 1
        karten[m] = dict(ax0=ax0, ax1=ax1, ay0=ay0, ay1=ay1, h=np.where(gueltig, h, -50).astype(np.float32),
                         g=gueltig.astype(np.float32), z0=int(d['zeile0']), s0=int(d['spalte0']),
                         mini=os.path.join(PROJ, 'daten', 'roh', 'minimap', m), wasser=wasser)
    # Gebiets-ID → oberste Zone (ParentAreaID-Kette)
    at = {int(r['ID']): int(r['ParentAreaID']) for r in csv.DictReader(open(os.path.join(PROJ, 'daten', 'roh', 'db2', 'AreaTable.csv'), encoding='utf-8'))}
    def oben(a):
        for _ in range(10):
            p = at.get(a, 0)
            if not p:
                return a
            a = p
        return a
    for m, k in karten.items():
        gb = np.load(os.path.join(PROJ, 'daten', 'abgeleitet', f'hoehe_{m}.npz'))['gebiet']
        u, inv = np.unique(gb, return_inverse=True)
        k['zone'] = np.array([oben(int(a)) if a else 0 for a in u], np.int32)[inv].reshape(gb.shape)
        k['erlaubt'] = (~np.isin(k['zone'], AUSGESCHLOSSEN)).astype(np.float32)
        # Chunks ohne Gebiet: nur weit weg von spielbarem Gelände ausschließen (Entwicklerinseln);
        # Lücken am Rand spielbarer Zonen (z. B. Kraterränder) bleiben Land
        mit = ((k['zone'] != 0) & (k['erlaubt'] > 0)).astype(np.uint8)
        nahe = cv2.dilate(mit, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
        # Trockene Chunks ohne Gebiet, die zusammenhängend an spielbares Gelände anschließen, sind Land (z. B. der Bereich
        # um Ahn'Qiraj im Südwesten Silithus' – sonst rechteckige „Kerbe“). Entwicklerinseln liegen isoliert im Meer.
        zs = k['zone'].shape
        nass_c = cv2.resize(k['wasser'], (zs[1], zs[0]), interpolation=cv2.INTER_AREA)
        daten_c = cv2.resize(k['g'], (zs[1], zs[0]), interpolation=cv2.INTER_AREA)
        trocken0 = ((k['zone'] == 0) & (daten_c > 0.5) & (nass_c < 0.5)).astype(np.uint8)
        _, lab = cv2.connectedComponents(trocken0, connectivity=8)
        beruehrt = np.unique(lab[(cv2.dilate(mit, np.ones((3, 3), np.uint8)) > 0) & (trocken0 > 0)])
        angebunden = np.isin(lab, beruehrt[beruehrt > 0])
        k['ohne'] = ((k['zone'] == 0) & (nahe == 0) & ~angebunden).astype(np.float32)
        if m in EIGENE:
            k['erlaubt'][:] = 1; k['ohne'][:] = 0
    _cache.update(K=K, karten=karten)
    return _cache


def _welt_aus_az(k, ax, ay):
    return (ay - k['ay0']) / k['ay1'], (ax - k['ax0']) / k['ax1']   # WeltX, WeltY


def felder(S, sp, ze, R):
    c = _lade(); K = c['K']
    w, h = KW + 2 * R, KH + 2 * R
    ox, oy = sp * KW - R, ze * KH - R                  # Ausgabepixel oben links (mit Rand)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float64) + ox + 0.5, np.arange(h, dtype=np.float64) + oy + 0.5)
    az_x, az_y = gx / S, gy / S
    hoehe = np.full((h, w), -50, np.float32); daten = np.zeros((h, w), bool); nass = np.ones((h, w), np.float32)
    schwebend = np.zeros((h, w), bool)
    mini = np.zeros((h, w, 3), np.uint8)
    px_m = None
    for m, k in c['karten'].items():
        wx, wy = _welt_aus_az(k, az_x, az_y)
        zeile = (32 * N - wx * N / T) - k['z0']; spalte = (32 * N - wy * N / T) - k['s0']
        if px_m is None:
            px_m = abs(1 / (k['ax1'] * S))
        drin = (zeile >= 0) & (spalte >= 0) & (zeile < k['h'].shape[0] - 1) & (spalte < k['h'].shape[1] - 1)
        if not drin.any():
            continue
        mz, ms = zeile.astype(np.float32), spalte.astype(np.float32)
        g = cv2.remap(k['g'], ms, mz, cv2.INTER_LINEAR, borderValue=0) > 0.5
        g &= drin
        if not g.any():
            continue
        hv = cv2.remap(k['h'], ms, mz, cv2.INTER_CUBIC, borderValue=-50)
        hoehe[g] = hv[g]; daten |= g
        if m in EIGENE:
            schwebend |= g
        wv = cv2.remap(k['wasser'], ms - 0.5, mz - 0.5, cv2.INTER_LINEAR, borderValue=1)
        nass[g] = wv[g]
        # Minimap: Kacheln im Bereich einsetzen (512 px je ADT-Kachel)
        t_lo = int(np.floor(spalte[g].min() / N + k['s0'] / N)); t_hi = int(np.floor(spalte[g].max() / N + k['s0'] / N))
        z_lo = int(np.floor(zeile[g].min() / N + k['z0'] / N)); z_hi = int(np.floor(zeile[g].max() / N + k['z0'] / N))
        x0t, y0t = t_lo, z_lo
        mos = np.zeros(((z_hi - z_lo + 1) * 512, (t_hi - t_lo + 1) * 512, 3), np.uint8)
        for ty in range(z_lo, z_hi + 1):
            for tx in range(t_lo, t_hi + 1):
                p = os.path.join(k['mini'], f'{tx}_{ty}.png')
                if os.path.exists(p):
                    mos[(ty - y0t) * 512:(ty - y0t + 1) * 512, (tx - x0t) * 512:(tx - x0t + 1) * 512] = cv2.imread(p)[..., ::-1]
        mx_ = ((spalte + k['s0']) / N - x0t) * 512; my_ = ((zeile + k['z0']) / N - y0t) * 512
        mv = cv2.remap(mos, mx_.astype(np.float32), my_.astype(np.float32), cv2.INTER_AREA if S < 20 else cv2.INTER_CUBIC, borderValue=0)
        mini[g] = mv[g]
    # Landmaske: Minimap-Wasser ist fast schwarz; weich und glatt (Konturen ohne Treppen)
    # Spielbare Fläche: Chunks mit Gebiet, ohne Entwickler-/geschlossene Bereiche
    spielbar = np.zeros((h, w), np.float32); ohne = np.zeros((h, w), np.float32)
    for m, k in c['karten'].items():
        wx, wy = _welt_aus_az(k, az_x, az_y)
        cz = (((32 * N - wx * N / T) - k['z0']) / 8 - 0.5).astype(np.float32); cs = (((32 * N - wy * N / T) - k['s0']) / 8 - 0.5).astype(np.float32)
        spielbar = np.maximum(spielbar, cv2.remap(k['erlaubt'], cs, cz, cv2.INTER_LINEAR, borderValue=0))
        ohne = np.maximum(ohne, cv2.remap(k['ohne'], cs, cz, cv2.INTER_NEAREST, borderValue=0))
    bildzone = np.zeros((h, w), np.float32)
    for z in K['zonen']:
        x, y, zw, zh = z['rect']
        if x * S > ox + w or y * S > oy + h or (x + zw) * S < ox or (y + zh) * S < oy:
            continue
        a = cv2.imread(os.path.join(PROJ, 'docs', z['bild']), cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255
        sx, sy = (az_x - x) / zw * a.shape[1] - 0.5, (az_y - y) / zh * a.shape[0] - 0.5
        bildzone = np.maximum(bildzone, cv2.remap(a, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0))
    spielbar = ((spielbar > 0.5) & ((ohne < 0.5) | (bildzone > 0.3))).astype(np.float32)
    # schwebende Insel (eigene Welt): nur Gelände über dem Abgrund
    spielbar *= ~(schwebend & ((hoehe < -150) | (bildzone < 0.3)))
    # Land: Geländedaten ohne Wasser (MH2O-Pegel), nur spielbare Fläche; glatt für saubere Konturen
    roh = (1 - nass) * daten * spielbar
    glatt = cv2.GaussianBlur(roh.astype(np.float32), (0, 0), max(1.0, S / 5))
    land = np.clip((glatt - 0.5) * 3.0 + 0.5, 0, 1)
    # Zonen aus den Gebiets-IDs der Geländechunks (33 m-Raster): je Zone weiches Indikatorfeld → glatte Grenzen
    zone = np.zeros((h, w), np.int32); erst = np.zeros((h, w), np.float32); zweit = np.zeros((h, w), np.float32)
    for m, k in c['karten'].items():
        wx, wy = _welt_aus_az(k, az_x, az_y)
        cz = ((32 * N - wx * N / T) - k['z0']) / 8 - 0.5; cs = ((32 * N - wy * N / T) - k['s0']) / 8 - 0.5
        ok = (cz > -1) & (cs > -1) & (cz < k['zone'].shape[0]) & (cs < k['zone'].shape[1])
        if not ok.any():
            continue
        z0_, z1_ = max(0, int(cz[ok].min()) - 3), min(k['zone'].shape[0], int(cz[ok].max()) + 4)
        s0_, s1_ = max(0, int(cs[ok].min()) - 3), min(k['zone'].shape[1], int(cs[ok].max()) + 4)
        grob = k['zone'][z0_:z1_, s0_:s1_]
        mz, ms = (cz - z0_).astype(np.float32), (cs - s0_).astype(np.float32)
        for a in np.unique(grob):
            if a == 0:
                continue
            ind = cv2.GaussianBlur((grob == a).astype(np.float32), (0, 0), 0.8)
            v = cv2.remap(ind, ms, mz, cv2.INTER_CUBIC, borderValue=0)
            v[~ok] = 0
            hoeher = v > erst
            zweit = np.where(hoeher, erst, np.maximum(zweit, v))
            zone = np.where(hoeher, a, zone); erst = np.where(hoeher, v, erst)
    diff = erst - zweit
    gy_, gx_ = np.gradient(diff)
    grenze = diff / np.maximum(np.hypot(gx_, gy_), 1e-4) / 2          # ≈ Pixelabstand zur Linie erst == zweit
    grenze[(zweit < 0.05) | (zone == 0)] = 1e4
    return dict(hoehe=hoehe, daten=daten, land=land, mini=mini, zone=zone, grenze=grenze, px_m=px_m, S=S, R=R, ox=ox, oy=oy,
                nass=nass, spielbar=spielbar)   # nass/spielbar: zur Fehlersuche
