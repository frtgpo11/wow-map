"""Vergleicht den Export des Add-ons KartenExport mit docs/daten und schreibt nur Abweichungen.

Aufruf: python werkzeuge/pruefe_export.py [SavedVariables.lua]  ->  karten-pruefung.md
"""
import csv
import datetime
import difflib
import glob
import json
import math
import os
import re
import sys

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SV = 'D:/Spiele/World of Warcraft/_forever_/WTF/Account/*/SavedVariables/KartenExport.lua'
W, H = 1002, 668
M_JE_PX = 44.8
TOL_PX = 2.0  # Flugpunkte, Städte, Zonenrahmen: ca. 90 m
TOK = re.compile(r'"(?:\\.|[^"\\])*"|-?\d+(?:\.\d+)?(?:e-?\d+)?|[\[\]{}=]|[A-Za-z_]\w*|--[^\n]*')


def lies_lua(pfad):
    """Minimaler Leser für eine SavedVariables-Tabelle."""
    t = [x for x in TOK.findall(open(pfad, encoding='utf-8').read()) if not x.startswith('--')]
    i = 2  # Name und '=' überspringen

    def wert():
        nonlocal i
        x = t[i]
        i += 1
        if x == '{':
            d, n = {}, 1
            while t[i] != '}':
                if t[i] == '[':
                    i += 1
                    k = wert()
                    i += 2
                    d[k] = wert()
                else:
                    d[n] = wert()
                    n += 1
            i += 1
            return d
        if x[0] == '"':
            return x[1:-1].replace('\\"', '"').replace('\\\\', '\\')
        if x in ('true', 'false', 'nil'):
            return {'true': True, 'false': False, 'nil': None}[x]
        return float(x) if '.' in x or 'e' in x else int(x)

    return wert()


def lies_js(name):
    s = open(os.path.join(PROJ, 'docs', 'daten', name), encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def main():
    pfade = sys.argv[1:] or glob.glob(SV)
    if not pfade:
        raise SystemExit('KartenExport.lua nicht gefunden')
    db = lies_lua(max(pfade, key=os.path.getmtime))
    M = db['maps']
    O, K = lies_js('orte.js'), lies_js('karten.js')
    ersetzen = json.load(open(os.path.join(PROJ, 'daten', 'deutsche_namen.json'), encoding='utf-8'))['ersetzen']

    def de(s):
        for a, b in ersetzen.items():
            s = s.replace(a, b)
        return s

    def az(mapid, x, y):
        """Punkt (0..1) der Kontinentkarte in Azeroth-Pixel."""
        l, r, t, b = (M[mapid]['onParent'][n] for n in (1, 2, 3, 4))
        return [(l + x * (r - l)) * W, (t + y * (b - t)) * H]

    def rahmen(mapid):
        """Ausdehnung einer Zone in Azeroth-Pixeln [x, y, breite, höhe], aus Weltkoordinaten."""
        m = M[mapid]
        c = M.get(m.get('continent'))
        if not c or m.get('world') != c.get('world') or 'topLeft' not in m:
            return None
        tl, br = c['topLeft'], c['bottomRight']
        ecken = [az(m['continent'], (tl[2] - p[2]) / (tl[2] - br[2]), (tl[1] - p[1]) / (tl[1] - br[1]))
                 for p in (m['topLeft'], m['bottomRight'])]
        return [ecken[0][0], ecken[0][1], ecken[1][0] - ecken[0][0], ecken[1][1] - ecken[0][1]]

    def rahmen_fehler(ist, soll):
        kanten = lambda r: (r[0], r[1], r[0] + r[2], r[1] + r[3])
        return max(abs(a - b) for a, b in zip(kanten(ist), kanten(soll)))

    def meter(px):
        return f'{px * M_JE_PX:.0f} m'

    ab = {}  # Abschnitt -> Zeilen

    def melde(abschnitt, zeile):
        ab.setdefault(abschnitt, []).append(zeile)

    # --- Kontinente, Zonen, Städte ------------------------------------------------
    for k in K['kontinente']:
        m = M.get(k['id'])
        if not m:
            melde('Kontinente', f"{k['name']} ({k['id']}): nicht im Spiel")
            continue
        if de(m['name']) != k['name']:
            melde('Kontinente', f"{k['id']}: Karte „{k['name']}“, Spiel „{m['name']}“")
        a, b = az(k['id'], 0, 0), az(k['id'], 1, 1)
        f = rahmen_fehler(k['rect'], [a[0], a[1], b[0] - a[0], b[1] - a[1]])
        if f > TOL_PX:
            melde('Kontinente', f"{k['name']}: Lage weicht um {meter(f)} ab")

    for liste, titel in ((K['zonen'], 'Zonen'), (K['staedte'], 'Hauptstädte')):
        for z in liste:
            m = M.get(z['id'])
            wer = f"{z['name']} ({z['id']})"
            if not m:
                melde(titel, f'{wer}: nicht im Spiel')
                continue
            if de(m['name']) != z['name']:
                melde(titel, f"{wer}: Name im Spiel „{m['name']}“")
            if z.get('schematisch'):
                continue
            if m.get('continent') != z['kontinent']:
                melde(titel, f"{wer}: Kontinent im Spiel {m.get('continent')}, Karte {z['kontinent']}")
            r = rahmen(z['id'])
            if r and rahmen_fehler(z['rect'], r) > TOL_PX:
                melde(titel, f"{wer}: Rahmen weicht um {meter(rahmen_fehler(z['rect'], r))} ab; "
                             f"Spiel {[round(v, 1) for v in r]}, Karte {[round(v, 1) for v in z['rect']]}")

    bekannt = {z['id'] for z in K['zonen'] + K['staedte']}
    bg = []
    for i, m in sorted(M.items()):
        if m['type'] not in (3, 6) or i in bekannt:
            continue
        if m.get('world') not in (0, 1) and m['type'] == 3:
            continue  # zweite Kartenversion der Zephras-Insel
        if m['type'] == 6 and not m.get('pois'):
            bg.append(m['name'])
            continue
        melde('Fehlt auf der Karte', f"Karte „{m['name']}“ ({i}, Typ {m['type']}, unter {M.get(m['parent'], {}).get('name')})")

    # --- Stadtmarken der Weltkarte ------------------------------------------------
    marken = {de(p['name']): [p['pos'][1] * W, p['pos'][2] * H] for p in M[947].get('pois', {}).values()}
    staedte = {s['name']: s for s in O['hauptstaedte']}
    for n, pos in marken.items():
        if n not in staedte:
            melde('Hauptstädte', f'{n}: Stadtmarke im Spiel, fehlt auf der Karte')
            continue
        d = math.dist(pos, staedte[n]['pos'])
        if d > TOL_PX:
            melde('Hauptstädte', f"{n}: Symbol {meter(d)} neben der Stadtmarke des Spiels; "
                                 f"Spiel [{pos[0]:.1f}, {pos[1]:.1f}], Karte {staedte[n]['pos']}")

    # --- Flugpunkte ---------------------------------------------------------------
    taxi = {}
    for c in (1414, 1415):
        for t in M[c].get('taxi', {}).values():
            x, y = t['pos'][1], t['pos'][2]
            if 0 <= x <= 1 and 0 <= y <= 1 and not t['name'].startswith('zz'):
                taxi.setdefault(t['id'], {'name': de(t['name']), 'pos': az(c, x, y),
                                          'fraktion': {0: 'neutral', 1: 'horde', 2: 'allianz'}.get(t.get('faction'))})
    gesehen = set()
    for f in O['flugpunkte']:
        wer = f"{f['name']} ({f['fraktion']})"
        t = taxi.get(f['taxi'])
        if not t:
            melde('Flugpunkte', f"{wer}: kein Flugpunkt {f['taxi']} im Spiel")
            continue
        gesehen.add(f['taxi'])
        if t['name'] != f['name']:
            melde('Flugpunkte', f"{wer}: Name im Spiel „{t['name']}“")
        if t['fraktion'] != f['fraktion']:
            melde('Flugpunkte', f"{wer}: Fraktion im Spiel {t['fraktion']}")
        d = math.dist(t['pos'], f['pos'])
        if d > TOL_PX:
            melde('Flugpunkte', f'{wer}: Lage weicht um {meter(d)} ab')
    for i, t in sorted(taxi.items()):
        if i not in gesehen:
            melde('Flugpunkte', f"fehlt: {t['name']} (Nr. {i}, {t['fraktion']}) [{t['pos'][0]:.1f}, {t['pos'][1]:.1f}]")

    # --- Namen ohne Position im Export (Orte, Instanzen) --------------------------
    namen = {de(n) for n in db['areas'].values() if n}
    namen |= {de(m['name']) for m in M.values()}
    namen |= {de(p['name']) for m in M.values() for p in m.get('pois', {}).values()}
    tabellen = {}  # Namen aus den Client-Tabellen (Kartenmarken, Instanzen, Gruppensuche)
    for pfad in glob.glob(os.path.join(PROJ, 'daten', 'roh', 'db2', '*.csv')):
        for r in csv.DictReader(open(pfad, encoding='utf-8-sig')):
            for k, v in r.items():
                if k and 'Name' in k and v:
                    tabellen.setdefault(de(v), set()).add(os.path.basename(pfad)[:-4])

    def pruefe_name(n, art):
        if n in namen:
            return
        nah = difflib.get_close_matches(n, namen, 1, 0.6)
        nah = f' – ähnlichster Gebietsname: „{nah[0]}“' if nah else ''
        if n in tabellen:
            zeile = f"{n} (so in {', '.join(sorted(tabellen[n]))}){nah}"
            abschnitt = 'Hinweis: Client schreibt selbst uneinheitlich'
        else:
            zeile, abschnitt = f'{art}: {n}{nah}', 'Namen, die der Client nirgends kennt'
        if zeile not in ab.get(abschnitt, []):
            melde(abschnitt, zeile)

    for s in O['siedlungen']:
        pruefe_name(s['name'], 'Ort')
    for i in O['instanzen']:
        for t in [i] + i.get('teile', []):
            if t.get('name'):
                pruefe_name(t['name'], 'Instanz')
    zonen = {z['id']: z['name'] for z in K['zonen'] + K['staedte']}
    for r in O['reisen']:
        if zonen.get(r['zone_id']) != r['zone']:
            melde('Reisen', f"{r['name']}: Zone „{r['zone']}“ passt nicht zu Karte {r['zone_id']}")

    # --- Bericht ------------------------------------------------------------------
    stand = re.search(r'\d+\.\d+\.\d+\.\d+', O['quellen']['client'])
    out = ['# Kartenprüfung gegen den Spielclient', '',
           f"Stand {datetime.date.today():%d.%m.%Y}. Spiel: {db['version']}.{db['build']} ({db['locale']}), "
           f"Kartendaten: {stand.group() if stand else '?'}. Toleranz {meter(TOL_PX)}.", '',
           'Nur Abweichungen. Geprüft: Kontinente, Zonen, Hauptstädte, Flugpunkte (Name, Lage, Fraktion), '
           'Namen der Orte und Instanzen.', '',
           'Nicht prüfbar (das Spiel liefert keine Position): Lage der Orte, Instanz-Eingänge, Schiffs- und '
           'Zeppelin-Anleger.', '']
    for titel, zeilen in sorted(ab.items(), key=lambda kv: kv[0].startswith('Hinweis')):
        out += [f'## {titel} ({len(zeilen)})', ''] + [f'- {z}' for z in zeilen] + ['']
    if not ab:
        out += ['Keine Abweichungen.', '']
    if bg:
        out += ['Nicht gewertet: Schlachtfeld-Karten (' + ', '.join(bg) + ').', '']
    open(os.path.join(PROJ, 'karten-pruefung.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print(f"{len(db['maps'])} Karten, {len(taxi)} Flugpunkte im Spiel, {len(O['flugpunkte'])} auf der Karte; "
          + ', '.join(f'{k}: {len(v)}' for k, v in ab.items()))


if __name__ == '__main__':
    main()
