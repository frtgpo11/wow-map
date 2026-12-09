"""Seewege für Schiffslinien, die als Bogen über Land laufen würden.

Seit 09.12.2026 nur Rückfall: Alle Schiffslinien folgen ihrem Fahrweg aus dem Client (baue_daten.py, setze_fahrwege;
Bericht recherche/fahrwege_2026-12-09.md). Nur für eine Linie ohne Fahrweg im Client wieder verwenden.

Sucht auf der Wassermaske der Gemälde-Übersicht (docs/karten/design_gemaelde.webp) den kürzesten Weg über das Meer
(Kosten steigen nahe der Küste, damit die Linie frei im Wasser liegt), vereinfacht ihn auf wenige Wegpunkte und
schreibt sie nach daten/ergaenzungen.json, Feld "seewege" (Schlüssel: Liniename@Startpunkt). baue_daten.py setzt sie ein.

Aufruf: python werkzeuge/seewege.py   (danach python werkzeuge/baue_daten.py)
Himmelsschiffe (Insel Zephras) fliegen und bleiben Bögen.
"""
import heapq
import json
import math
from collections import deque
from pathlib import Path

from PIL import Image

WURZEL = Path(__file__).resolve().parent.parent
ERG = WURZEL / 'daten' / 'ergaenzungen.json'
W, H, R = 1002, 668, 2          # Kartenraum, Rasterweite in Kartenpixeln
LAND_GRENZE = 0.08               # Anteil Land auf dem Bogen, ab dem ein Seeweg gesucht wird


def lade_orte():
    t = (WURZEL / 'docs' / 'daten' / 'orte.js').read_text(encoding='utf-8')
    return json.loads(t[t.index('{'):t.rindex('}') + 1])


def wassermaske():
    im = Image.open(WURZEL / 'docs' / 'karten' / 'design_gemaelde.webp').convert('RGB').resize((W // R, H // R))
    px = im.load()
    return [[(lambda c: c[2] > c[0] + 15 and c[2] > c[1] - 5)(px[x, y]) for x in range(W // R)] for y in range(H // R)]


def kuestenabstand(m):
    gw, gh = len(m[0]), len(m)
    d = [[0 if not m[y][x] else 10 ** 9 for x in range(gw)] for y in range(gh)]
    q = deque((x, y) for y in range(gh) for x in range(gw) if not m[y][x])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < gw and 0 <= ny < gh and d[ny][nx] > d[y][x] + 1:
                d[ny][nx] = d[y][x] + 1
                q.append((nx, ny))
    return d


def bogen(a, b, n=200):
    mx, my, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]
    c = (mx - dy * 0.15, my + dx * 0.15)   # wie app.js
    return [((1 - f) ** 2 * a[0] + 2 * (1 - f) * f * c[0] + f * f * b[0],
             (1 - f) ** 2 * a[1] + 2 * (1 - f) * f * c[1] + f * f * b[1]) for f in (i / n for i in range(n + 1))]


def naechstes_wasser(m, p):
    gx, gy = int(p[0] / R), int(p[1] / R)
    best = None
    for r in range(0, 40):
        for y in range(gy - r, gy + r + 1):
            for x in range(gx - r, gx + r + 1):
                if 0 <= x < len(m[0]) and 0 <= y < len(m) and m[y][x]:
                    dd = (x - gx) ** 2 + (y - gy) ** 2
                    if best is None or dd < best[0]:
                        best = (dd, (x, y))
        if best:
            return best[1]
    raise SystemExit(f'Kein Wasser nahe {p}')


def suche(m, dist, s, z):
    gw, gh = len(m[0]), len(m)
    kosten = lambda x, y: 1 + 6 / (1 + dist[y][x])   # küstennah teurer
    offen = [(0, s)]
    g = {s: 0}
    vor = {}
    nb = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
    while offen:
        _, p = heapq.heappop(offen)
        if p == z:
            break
        for dx, dy in nb:
            q = (p[0] + dx, p[1] + dy)
            if not (0 <= q[0] < gw and 0 <= q[1] < gh) or not m[q[1]][q[0]]:
                continue
            ng = g[p] + math.hypot(dx, dy) * kosten(*q)
            if ng < g.get(q, 1e18):
                g[q] = ng
                vor[q] = p
                heapq.heappush(offen, (ng + math.dist(q, z), q))
    if z not in vor:
        raise SystemExit('Kein Seeweg gefunden')
    weg = [z]
    while weg[-1] != s:
        weg.append(vor[weg[-1]])
    return weg[::-1]


def vereinfache(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    L = math.dist(a, b) or 1
    i, dmax = 0, 0
    for k in range(1, len(pts) - 1):
        p = pts[k]
        d = abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L
        if d > dmax:
            i, dmax = k, d
    if dmax <= eps:
        return [a, b]
    return vereinfache(pts[:i + 1], eps)[:-1] + vereinfache(pts[i:], eps)


def main():
    O = lade_orte()
    m = wassermaske()
    dist = kuestenabstand(m)
    wasser = lambda p: m[min(int(p[1] / R), len(m) - 1)][min(int(p[0] / R), len(m[0]) - 1)]
    erg = json.loads(ERG.read_text(encoding='utf-8'))
    seewege = {}
    for l in O['reiselinien']:
        if l['art'] != 'boot' or 'Zephras' in l['name'] or 'Zephras' in l.get('name_client', ''):
            continue
        a, b = l['linie'][0], l['linie'][-1]
        pts = bogen(a, b)
        land = sum(not wasser(p) for p in pts[5:-5]) / len(pts[5:-5])
        if land < LAND_GRENZE:
            continue
        weg = suche(m, dist, naechstes_wasser(m, a), naechstes_wasser(m, b))
        knoten = vereinfache([(x * R + R / 2, y * R + R / 2) for x, y in weg], 6)
        linie = [a] + [[round(x, 1), round(y, 1)] for x, y in knoten[1:-1]] + [b]
        schl = f"{l.get('name_client', l['name'])}@{round(a[0])},{round(a[1])}"
        seewege[schl] = linie
        print(f'{schl}: Land {land:.0%} -> {len(linie)} Punkte')
    erg['seewege'] = seewege
    # Format der Datei beibehalten: Listen von Objekten je Eintrag eine Zeile, CRLF
    teile = []
    for k, v in erg.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            inner = ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in v)
            teile.append(f' {json.dumps(k)}: [\n{inner}\n ]')
        else:
            teile.append(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}')
    ERG.write_text('{\n' + ',\n'.join(teile) + '\n}\n', encoding='utf-8', newline='\r\n')


if __name__ == '__main__':
    main()
