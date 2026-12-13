"""Gegenrichtung zu pruefe_lage.py: Was kennt der Forever-Client, das auf der Karte fehlt?

Vergleicht Client-Tabellen (daten/roh/db2) mit docs/daten/orte.js und gibt nur die Lücken aus.
Aufruf: python werkzeuge/pruefe_fehlendes.py
"""
import csv, json, os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
PROJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def tabelle(name):
    with open(os.path.join(PROJ, 'daten', 'roh', 'db2', name + '.csv'), encoding='utf-8') as f:
        return list(csv.DictReader(f))


s = open(os.path.join(PROJ, 'docs', 'daten', 'orte.js'), encoding='utf-8').read()
O = json.loads(s[s.index('{'):s.rindex('}') + 1])


def norm(t):
    t = t.lower().replace('stormwind', 'sturmwind')
    return re.sub(r'^(der|die|das) |[^a-zäöüß0-9]', '', t)


bekannt = set()
for schluessel in ('zonen', 'hauptstaedte', 'siedlungen', 'instanzen', 'flugpunkte', 'reisen', 'gasthaeuser'):
    for e in O[schluessel]:
        for feld in ('name', 'name_client', 'ort', 'zielzone'):
            v = e.get(feld)
            if isinstance(v, str) and v:
                bekannt.add(norm(v))
                bekannt.update(norm(x) for x in re.split(r'[,:(–/]', v) if x.strip())


def fehlt(name):
    n = norm(name)
    return n and not any(n == b or (len(n) > 5 and n in b) or (len(b) > 5 and b in n) for b in bekannt)


def ausgabe(titel, namen):
    namen = sorted(set(namen))
    print(f'\n## {titel}: {len(namen)}')
    if namen:
        print('; '.join(namen))


ausgabe('Weltkarten-Zonen ohne Zone auf der Karte (UiMap Typ 3)',
        [f"{r['Name_lang']} [{r['ID']}]" for r in tabelle('UiMap') if r['Type'] in ('3', '6') and fehlt(r['Name_lang'])])

karten = {r['ID']: r for r in tabelle('Map')}
for typ, titel in (('1', 'Dungeons'), ('2', 'Schlachtzüge'), ('3', 'Schlachtfelder'), ('4', 'Arenen')):
    ausgabe(f'{titel} laut Map ohne Eintrag (i = ohne Boss und ohne Gruppensuche)',
            [f"{r['MapName_lang']} [{i}]" for i, r in karten.items() if r['InstanceType'] == typ and fehlt(r['MapName_lang'])])

gruppe = {r['MapID'] for r in tabelle('GroupFinderActivity')} | {r['MapID'] for r in tabelle('DungeonEncounter')}
ausgabe('davon mit Boss oder Gruppensuche', [f"{karten[m]['MapName_lang']} [{m}]" for m in gruppe
                                            if m in karten and karten[m]['InstanceType'] != '0' and fehlt(karten[m]['MapName_lang'])])

ausgabe('Flugpunkte (TaxiNodes, Kontinent 0/1) ohne Punkt auf der Karte',
        [f"{r['Name_lang']} [Flags {r['Flags']}]" for r in tabelle('TaxiNodes')
         if r['ContinentID'] in ('0', '1') and fehlt(r['Name_lang'].split(',')[0])])

ausgabe('Kartenorte des Clients (AreaPOI, Kontinent 0/1) ohne Gegenstück',
        [r['Name_lang'] for r in tabelle('AreaPOI') if r['ContinentID'] in ('0', '1') and fehlt(r['Name_lang'])])

# Gebiete, die der Client auf der Zonenkarte beschriftet (WorldMapOverlay → AreaTable)
gebiete = {r['ID']: r for r in tabelle('AreaTable')}
ov = {r[f'AreaID_{i}'] for r in tabelle('WorldMapOverlay') for i in range(4)} - {'0'}
ausgabe('Gebiete der Zonenkarten (WorldMapOverlay) ohne Ort',
        [gebiete[a]['AreaName_lang'] for a in ov if a in gebiete and fehlt(gebiete[a]['AreaName_lang'])])
