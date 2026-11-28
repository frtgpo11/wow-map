"""Liest Fakten aus dem Forever-Add-on Leatrix Maps (lokal installiert) und schreibt
daten/abgeleitet/leatrix.json:
  - symbole: Dungeons, Raids, Flugpunkte, Schiffe/Zeppeline/Bahn, Portale, Geistheiler, Zonenübergänge
             je UiMapID mit Zonen-Koordinaten (0–100), deutschem Namen, Stufen, Ziel-UiMap
  - stufen:  Stufenbereich und Mindest-Angelfertigkeit je UiMapID
Es werden keine Add-on-Dateien kopiert, nur Fakten übernommen (Quelle wird auf der Seite genannt).
"""
import json, os, re

ADDON = r'D:\Spiele\World of Warcraft\_forever_\Interface\AddOns\Leatrix_Maps'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'daten', 'abgeleitet')
os.makedirs(OUT, exist_ok=True)


def lese(n):
    return open(os.path.join(ADDON, n), encoding='utf-8-sig').read()


def locale_de():
    s = lese('Leatrix_Maps_Locale.lua')
    a = s.index('if GameLocale == "deDE" then')
    b = s.index('\nend', a)
    L = {}
    for m in re.finditer(r'L\["((?:[^"\\]|\\.)*)"\]\s*=\s*"((?:[^"\\]|\\.)*)"', s[a:b]):
        L[m.group(1).replace('\\"', '"')] = m.group(2).replace('\\"', '"')
    return L


def teile(s):
    """Trennt eine Lua-Argumentliste an Kommas auf oberster Ebene."""
    out, tiefe, cur, q = [], 0, '', None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in '"\'':
            q = ch
        elif ch in '([{':
            tiefe += 1
        elif ch in ')]}':
            tiefe -= 1
        elif ch == ',' and tiefe == 0:
            out.append(cur.strip()); cur = ''; continue
        cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def text(expr, L, en=False):
    if expr in ('nil', ''):
        return None
    teile_ = [t.strip() for t in expr.split('..')]
    res = ''
    for t in teile_:
        m = re.fullmatch(r'L\["(.*)"\]', t)
        if m:
            res += m.group(1) if en else L.get(m.group(1), m.group(1))
        elif t.startswith('"'):
            res += t.strip('"')
        else:
            res += t
    return res


def zahl(v):
    try:
        return float(v)
    except ValueError:
        return None


def main():
    L = locale_de()
    s = lese('Leatrix_Maps_Icons.lua')
    symbole = []
    aktuell = None
    for line in s.splitlines():
        m = re.match(r'\s*--\[\[(.*?)\]\]\s*\[(\d+)\]\s*=\s*{', line)
        if m:
            aktuell = int(m.group(2)); continue
        m = re.match(r'\s*{(".*)},?\s*(--.*)?$', line)
        if m and aktuell:
            a = teile(m.group(1))
            typ = a[0].strip('"')
            e = {'karte': aktuell, 'typ': typ, 'x': zahl(a[1]), 'y': zahl(a[2]),
                 'name': text(a[3], L), 'name_en': text(a[3], L, en=True), 'info': text(a[4], L) if len(a) > 4 else None}
            if typ in ('Dungeon', 'Raid', 'Dunraid') and len(a) > 7:
                e['stufe'] = [zahl(a[6]), zahl(a[7])]
            if len(a) > 12 and zahl(a[12]) is not None:
                e['ziel'] = int(zahl(a[12]))
            symbole.append(e)
    # Stufenbereiche aus Leatrix_Maps.lua
    t = lese('Leatrix_Maps.lua')
    stufen = {}
    for m in re.finditer(r'\[(\d{4})\]\s*=\s*{([^}]*)}', t):
        body = m.group(2)
        mi = re.search(r'minLevel\s*=\s*(\d+)', body); ma = re.search(r'maxLevel\s*=\s*(\d+)', body)
        fi = re.search(r'minFish\s*=\s*"?([^",]+)"?', body)
        if mi or fi:
            stufen[m.group(1)] = {'min': int(mi.group(1)) if mi else None, 'max': int(ma.group(1)) if ma else None,
                                  'angeln': fi.group(1).strip() if fi else None}
    version = re.search(r'Leatrix Maps ([\d.]+) \(([^)]*)\)', t)
    json.dump({'quelle': 'Leatrix Maps ' + (version.group(1) + ' (' + version.group(2) + ')' if version else ''),
               'symbole': symbole, 'stufen': stufen},
              open(os.path.join(OUT, 'leatrix.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(e['typ'] for e in symbole), len(stufen), 'Stufenbereiche')


if __name__ == '__main__':
    main()
