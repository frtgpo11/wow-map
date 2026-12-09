"""Prüft die Lage der Kartenpunkte gegen unabhängige Forever-Quellen und schreibt
recherche/lagepruefung_<JJJJ-MM-TT>.md.

Aufruf:  python werkzeuge/pruefe_lage.py           (nach baue_daten.py)
         python werkzeuge/pruefe_lage.py --build   (zusätzlich: gibt es einen neueren Client auf wago.tools?)
         python werkzeuge/pruefe_lage.py --messung DATEI --bericht DATEI   (Test: andere Messdatei, Bericht woanders hin)

Vergleiche (Abstände in Metern = Yards im Spiel, 1 Kartenpixel ≈ 44,7 Meter):
- alle Punktarten  gegen Messungen im Spiel (Add-on WoWMapMessung, SavedVariables) – stärkste Quelle
- Flugpunkte       gegen TaxiNodes (Client)
- Dungeons/Raids   gegen Map.Corpse (Client: Punkt, an dem man nach dem Tod vor der Instanz steht)
- Dungeons/Raids   gegen das Dungeon Journal des Add-ons NaowhForever (aus dem lokalen Forever-Client)
- Geistheiler      gegen Wowhead Forever (Schnappschuss daten/roh/wowhead/geistheiler_6491.json)
- Gasthäuser       gegen die Rastgebiet-Auslöser (AreaTrigger, Client)
- ergänzte Orte    gegen das Gelände-Gebiet des Clients (daten/abgeleitet/hoehe_*.npz)
Bekannte, begründete Abweichungen stehen in BEKANNT; alles andere über der Schwelle ist „neu – prüfen“.
"""
import csv, datetime, glob, importlib.util, json, math, os, re, sys, tempfile, urllib.request
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HIER, '..'))
DB = os.path.join(PROJ, 'daten', 'roh', 'db2')
SPIEL = r'D:\Spiele\World of Warcraft\_forever_'
NAOWH = os.path.join(SPIEL, 'Interface', 'AddOns', 'NaowhForever_DungeonJournal')
MESSUNG = os.path.join(SPIEL, 'WTF', 'Account', '*', 'SavedVariables', 'WoWMapMessung.lua')
if '--messung' in sys.argv:
    MESSUNG = sys.argv[sys.argv.index('--messung') + 1]
M_PRO_PX = 44.7
SCHWELLE = {'flug': 50, 'client': 350, 'naowh': 150, 'geist': 90, 'gast': 70, 'instanz': 150}
ZUORDNUNG = 200   # Meter: ein gemessener Punkt ohne Kennung gehört zum nächsten Kartenpunkt bis zu diesem Abstand

# Add-on-Schlüssel → unser Name (mehrere Flügel → ein Kartensymbol: es zählt der nächste Eingang)
NAOWH_ZU = {'AlcazPrison': 'Gefängnis von Alcaz', 'BarrowDeeps': 'Die Tiefengrabhügel', 'BlackfathomDeeps': 'Blackfathom-Tiefe',
            'BlackmawHold': 'Die Schwarzschlundfeste', 'BlackrockDepths': 'Der Blackrock', 'LowerBlackrockSpire': 'Der Blackrock',
            'UpperBlackrockSpire': 'Der Blackrock', 'Dalaran': 'Dalaran', 'Deadmines': 'Die Todesminen', 'DireMaulEast': 'Düsterbruch (Ost)',
            'DireMaulNorth': 'Düsterbruch (Nord)', 'DireMaulWest': 'Düsterbruch (West)', 'DrownedCity': 'Die Versunkene Stadt',
            'ExcavationSite': 'Ausgrabungsstätte: Sumpfland', 'Gnomeregan': 'Gnomeregan', 'HallOfThanes': 'Die Halle der Thanen',
            'HyjalSummit': 'Hyjalgipfel', 'Kroldok': "Feste Krol'dok", 'Maraudon': 'Maraudon', 'OnyxiasLair': 'Onyxias Hort',
            'RagefireChasm': 'Ragefireabgrund', 'RazorfenDowns': 'Hügel von Razorfen', 'RazorfenKraul': 'Kral von Razorfen',
            'RuinsOfLordaeron': 'Die Ruinen von Lordaeron', 'ScarletMonasteryArmory': 'Das Scharlachrote Kloster',
            'ScarletMonasteryCathedral': 'Das Scharlachrote Kloster', 'ScarletMonasteryGraveyard': 'Das Scharlachrote Kloster',
            'ScarletMonasteryLibrary': 'Das Scharlachrote Kloster', 'Scholomance': 'Scholomance', 'ShadowfangKeep': 'Burg Shadowfang',
            'ShapersTerrace': 'Terrasse des Formers', 'Stockade': 'Das Verlies', 'Stratholme': 'Stratholme', 'SunkenTemple': 'Versunkener Tempel',
            'Uldaman': 'Uldaman', 'WailingCaverns': 'Die Höhlen des Wehklagens', 'ZulFarrak': "Zul'Farrak"}
# Client-Karten-ID → unser Name, wo die Namen abweichen (sonst gleicher Name)
MAP_ZU = {34: ['Das Verlies'], 36: ['Die Todesminen'], 43: ['Die Höhlen des Wehklagens'], 189: ['Das Scharlachrote Kloster'],
          229: ['Der Blackrock'], 429: ['Düsterbruch (Ost)', 'Düsterbruch (West)', 'Düsterbruch (Nord)']}

BEKANNT = {
    ('naowh', 'Dalaran'): 'NaowhForever setzt den Eingang mitten in die Stadt. Der Wowhead-Leitfaden (Alteracgebirge 8,0 / 61,2), Leatrix und der Team-Atlas liegen auf unserem Punkt am Lordameresee (Kanalisation).',
    ('naowh', 'Ausgrabungsstätte: Sumpfland'): 'NaowhForever liegt bei den Thelgenfelsen; unser Punkt (Leatrix) liegt im Client-Gebiet „Ausgrabungsstätte: Sumpfland“.',
    ('naowh', 'Der Blackrock'): 'Ein Symbol für den ganzen Berg; NaowhForever führt die Eingänge im Berg einzeln.',
    ('client', 'Düsterbruch (Nord)'): 'Der Client hat einen Punkt für alle drei Flügel; den Nord-Eingang bestätigt NaowhForever auf rund 30 Meter.',
    ('naowh', 'Hyjalgipfel'): 'Quellen uneinig: Wowhead 89,0 / 32,0 (unser Punkt), NaowhForever 85,3 / 33,0. Auf der Karte als „Lage ungefähr“ markiert; im Spiel prüfen.',
    ('spiel', 'Der Blackrock'): 'Ein Symbol für den ganzen Berg; die Eingänge im Berg liegen einzeln (wie bei NaowhForever).',
}
BESTAETIGT = {}   # (Schwellen-Art, Kartenpunkt) → Abstand der Messung im Spiel, gefüllt unter „Im Spiel gemessen“
ZU_SPIEL = {'client': 'instanz', 'naowh': 'instanz', 'flug': 'flug', 'geist': 'geist', 'gast': 'gast'}


def modul(name, datei):
    s = importlib.util.spec_from_file_location(name, os.path.join(HIER, datei))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


B = modul('baue_daten', 'baue_daten.py')
KF = modul('karte_felder', 'karte_felder.py')
O = json.loads(open(os.path.join(PROJ, 'docs', 'daten', 'orte.js'), encoding='utf-8').read().split('=', 1)[1].rsplit(';', 1)[0])
ERG = json.load(open(os.path.join(PROJ, 'daten', 'ergaenzungen.json'), encoding='utf-8'))
AT = {r['ID']: r['AreaName_lang'] for r in csv.DictReader(open(os.path.join(DB, 'AreaTable.csv'), encoding='utf-8'))}
_K = KF._lade()
_GEB = {m: np.load(os.path.join(PROJ, 'daten', 'abgeleitet', f'hoehe_{m}.npz')) for m in ('0', '1')}


def rows(t):
    return list(csv.DictReader(open(os.path.join(DB, t + '.csv'), encoding='utf-8')))


def m(px):
    return round(px * M_PRO_PX)


def gebiet(pos, umkreis=0):
    """Gebietsnamen des Client-Geländes am Kartenpunkt (umkreis = Nachbarfelder à ~33 Meter)."""
    for k in ('1', '0') if pos[0] < 480 else ('0', '1'):
        X, Y = KF._welt_aus_az(_K['karten'][k], pos[0], pos[1]); d = _GEB[k]; g = d['gebiet']
        r = int(((32 - X / 533.3333) * 128 - int(d['zeile0'])) // 8); c = int(((32 - Y / 533.3333) * 128 - int(d['spalte0'])) // 8)
        if 0 <= r < g.shape[0] and 0 <= c < g.shape[1] and g[r, c]:
            w = g[max(r - umkreis, 0):r + umkreis + 1, max(c - umkreis, 0):c + umkreis + 1]
            return sorted({AT.get(str(int(v)), str(v)) for v in np.unique(w) if v})
    return []


def zahl(v):
    return f'{v:.1f}'.replace('.', ',')


def zeile(*z):
    return '| ' + ' | '.join(str(v) for v in z) + ' |'


def bewerte(art, name, abstand, schwelle=None):
    """art = Quelle (BEKANNT-Schlüssel), schwelle = Schlüssel in SCHWELLE (Standard: art)."""
    if abstand <= SCHWELLE[schwelle or art]:
        return 'stimmt'
    if (ZU_SPIEL.get(art), symbol_von.get(name, name)) in BESTAETIGT:
        return 'im Spiel bestätigt'
    return 'bekannt' if (art, name) in BEKANNT else '**neu – prüfen**'


def lies_lua(text):
    """Liest eine SavedVariables-Datei (globale Tabellen, wie das Spiel sie schreibt) als dict.
    Tabellen mit den Schlüsseln 1..n werden Listen."""
    leer = re.compile(r'(?:\s+|--\[(=*)\[.*?\]\1\]|--[^\n]*)*', re.S)
    zeichenkette = {'"': re.compile(r'"((?:[^"\\]|\\.)*)"', re.S), "'": re.compile(r"'((?:[^'\\]|\\.)*)'", re.S)}
    zahl_re = re.compile(r'-?(?:0[xX][0-9a-fA-F]+|(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)')
    name_re = re.compile(r'[A-Za-z_]\w*')
    feld_re = re.compile(r'([A-Za-z_]\w*)\s*=(?!=)')
    flucht = {'n': '\n', 't': '\t', 'r': '\r', '\n': '\n'}
    i = 0

    def weiter():
        nonlocal i
        i = leer.match(text, i).end()

    def erwarte(z):
        nonlocal i
        weiter()
        if text[i:i + 1] != z:
            raise ValueError(f'„{z}“ erwartet an Stelle {i}')
        i += 1

    def wert():
        nonlocal i
        weiter()
        c = text[i:i + 1]
        if c == '{':
            i += 1
            tab, liste = {}, []
            while True:
                weiter()
                if text[i:i + 1] == '}':
                    i += 1
                    break
                if text[i] == '[':
                    i += 1
                    k = wert()
                    erwarte(']'); erwarte('=')
                    tab[k] = wert()
                elif feld := feld_re.match(text, i):
                    i = feld.end()
                    tab[feld[1]] = wert()
                else:
                    liste.append(wert())
                weiter()
                if text[i:i + 1] in (',', ';'):
                    i += 1
            tab.update(enumerate(liste, 1))
            if tab and sorted(k for k in tab if isinstance(k, int)) == list(range(1, len(tab) + 1)):
                return [tab[k] for k in range(1, len(tab) + 1)]
            return tab
        if c in zeichenkette:
            s = zeichenkette[c].match(text, i)
            i = s.end()
            return re.sub(r'\\(\d{1,3}|\n|.)', lambda g: chr(int(g[1])) if g[1].isdigit() else flucht.get(g[1], g[1]), s[1])
        if (w := name_re.match(text, i)) and w[0] in ('true', 'false', 'nil'):
            i = w.end()
            return {'true': True, 'false': False, 'nil': None}[w[0]]
        if z := zahl_re.match(text, i):
            i = z.end()
            v = z[0]
            if 'x' in v.lower():
                return int(v, 16)
            return int(v) if re.fullmatch(r'-?\d+', v) else float(v)
        raise ValueError(f'unerwartetes Zeichen {c!r} an Stelle {i}')

    erg = {}
    weiter()
    while i < len(text):
        w = name_re.match(text, i)
        if not w:
            raise ValueError(f'Name erwartet an Stelle {i}')
        i = w.end()
        erwarte('=')
        erg[w[0]] = wert()
        weiter()
    return erg


bericht, uebersicht, offen = [], [], []
pos_von = {i['name']: i['pos'] for i in O['instanzen']}
pos_von.update({t['name']: i['pos'] for i in O['instanzen'] for t in i.get('teile', [])})
symbol_von = {t['name']: i['name'] for i in O['instanzen'] for t in i.get('teile', [])}   # Teil-Instanz → Kartensymbol

# --- Im Spiel gemessen (Add-on WoWMapMessung) – stärkste Quelle --------------------------
SPIEL_ART = {'flugmeister': ('Flugmeister', 'flug'), 'gastwirt': ('Gastwirt', 'gast'), 'geistheiler': ('Geistheiler', 'geist'),
             'friedhof': ('Friedhof (Ankunft als Geist)', 'geist'), 'instanz': ('Instanz-Eingang', 'instanz')}
MAP_NAME = {int(r['ID']): r['MapName_lang'] for r in rows('Map')}


def lade_messungen():
    dateien, alle, fehler = sorted(glob.glob(MESSUNG)), [], []
    for f in dateien:
        try:
            db = lies_lua(open(f, encoding='utf-8', errors='replace').read()).get('WoWMapMessungDB') or {}
        except (ValueError, IndexError) as e:
            fehler.append(f'{f} nicht lesbar: {e}')
            continue
        liste = db.get('messungen') or []
        alle += [e for e in (liste.values() if isinstance(liste, dict) else liste) if isinstance(e, dict) and e.get('art') in SPIEL_ART]
        if isinstance(db.get('fehler'), dict):
            fehler.append(f'Add-on meldet einen Fehler: {db["fehler"].get("text")}')
    return dateien, alle, fehler


def mess_pos(e):
    """Azeroth-Pixel einer Messung: Zonenposition (UiMap, x/y 0–1), sonst Weltkoordinaten."""
    p = B.zone_zu_az(e.get('karte'), e['x'] * 100, e['y'] * 100) if e.get('x') is not None and e.get('y') is not None else None
    if not p and e.get('kontinent') is not None and e.get('wx') is not None:
        p = B.welt_zu_az(e['kontinent'], e['wx'], e['wy'])
    return p


def buendeln(liste):
    """Fasst Messungen derselben Stelle zusammen (gleiche Art und Kennung, unter 50 m), Lage nach Anzahl gemittelt."""
    gruppen = []
    for e in liste:
        n, kenn = e.get('anzahl') or 1, {'flugmeister': e.get('knoten'), 'gastwirt': e.get('npc'), 'instanz': e.get('instanz')}.get(e['art'])
        g = next((g for g in gruppen if g['art'] == e['art'] and g['kenn'] == kenn and math.dist(g['pos'], e['_pos']) * M_PRO_PX < 50), None)
        if not g:
            g = {'art': e['art'], 'kenn': kenn, 'pos': e['_pos'], 'n': 0, 'sx': 0.0, 'sy': 0.0, 'mess': []}
            gruppen.append(g)
        g['mess'].append(e)
        g['n'] += n; g['sx'] += e['_pos'][0] * n; g['sy'] += e['_pos'][1] * n
        g['pos'] = [g['sx'] / g['n'], g['sy'] / g['n']]
    return gruppen


def gegenstueck(g):
    """Kartenpunkt zu einer Messgruppe: (Anzeige, Lage, Name für BEKANNT/BESTAETIGT, Hinweis) oder None.
    Mit Kennung (Flugpunkt, NPC, Instanz) gilt der Kartenpunkt mit derselben Kennung, sonst der nächste bis ZUORDNUNG."""
    art, kenn, hinweis = g['art'], g['kenn'], ''
    if art == 'flugmeister':
        kand = [(f'Flugpunkt {f["name"]}', f['pos'], f['name']) for f in O['flugpunkte'] if not kenn or f.get('taxi') == kenn]
        mit_kennung = bool(kenn)
    elif art == 'gastwirt':
        gleich = [h for h in O['gasthaeuser'] if kenn and h.get('npc') == kenn]
        mit_kennung = bool(gleich)
        if not gleich:   # NPC-ID nicht auf der Karte: nächstes Gasthaus; mit anderer NPC-ID nur, wenn es ganz nah liegt
            h = min(O['gasthaeuser'], key=lambda h: math.dist(h['pos'], g['pos']))
            if kenn and h.get('npc'):
                if m(math.dist(h['pos'], g['pos'])) > SCHWELLE['gast']:
                    return None
                hinweis = f'NPC-ID weicht ab (Karte {h["npc"]}, im Spiel {kenn})'
            gleich = [h]
        kand = [(f'Gasthaus {h["name"]} ({h["zone"]})', h['pos'], h['name']) for h in gleich]
    elif art in ('geistheiler', 'friedhof'):
        kand = [(f'Geistheiler {h["zone"]}', h['pos'], tuple(h['pos'])) for h in O['geistheiler']]
        mit_kennung = False
    else:
        namen = MAP_ZU.get(kenn, [MAP_NAME.get(kenn)]) + [e.get('name') for e in g['mess']]
        kand = [(f'Eingang {symbol_von.get(n, n)}' + (f' ({n})' if n in symbol_von else ''), pos_von[n], symbol_von.get(n, n))
                for n in dict.fromkeys(namen) if n in pos_von]
        mit_kennung = True
    if not kand:
        return None
    a, p, schl = min(kand, key=lambda k: math.dist(k[1], g['pos']))
    if not mit_kennung and m(math.dist(p, g['pos'])) > ZUORDNUNG:
        return None
    return a, p, schl, hinweis


mess_dateien, messungen, mess_fehler = lade_messungen()
offen += [f'- {t}' for t in mess_fehler]
n_g = n_g_ok = n_fehlt = 0
spiel = []
for e in messungen:
    e['_pos'] = mess_pos(e)
for g in buendeln([e for e in messungen if e['_pos']]):
    text, schwelle = SPIEL_ART[g['art']]
    e0 = max(g['mess'], key=lambda e: e.get('anzahl') or 1)
    ort = f"{B.deutsch_text(B.zonenname(e0['karte']) or str(e0['karte']))} {zahl(e0['x'] * 100)} / {zahl(e0['y'] * 100)}"
    wer = e0.get('name') or e0.get('knotenname')
    gemessen = (f'{wer}, ' if wer else '') + ort + (f' ({e0["gebiet"]})' if e0.get('gebiet') else '')
    zeit = max(e.get('zeit') or 0 for e in g['mess'])
    anzahl = f'{g["n"]}' + (f' (zuletzt {datetime.date.fromtimestamp(zeit):%d.%m.%Y})' if zeit else '')
    if all(e.get('teleport') for e in g['mess']):
        spiel.append(zeile(text, gemessen, '–', '', 'nicht ausgewertet: Teleport oder Beschwörung, kein Eingang', anzahl))
        continue
    n_g += 1
    treffer = gegenstueck(g)
    if not treffer:
        n_fehlt += 1
        spiel.append(zeile(text, gemessen, '–', '', '**fehlt auf der Karte**', anzahl))
        offen.append(f'- {text} im Spiel gemessen, fehlt auf der Karte: {gemessen}')
        continue
    anzeige, p, schl, hinweis = treffer
    a = m(math.dist(p, g['pos']))
    erg = bewerte('spiel', schl, a, schwelle)
    if erg == 'stimmt':
        n_g_ok += 1
        BESTAETIGT[(schwelle, schl)] = a
    spiel.append(zeile(text, gemessen, anzeige, f'{a} m', erg + (f': {BEKANNT[("spiel", schl)]}' if erg == 'bekannt' else '') + (f'; {hinweis}' if hinweis else ''), anzahl))
    if erg.startswith('**'):
        offen.append(f'- {anzeige}: im Spiel {a} m daneben gemessen ({text}: {gemessen})')
    if hinweis:
        offen.append(f'- {anzeige}: {hinweis}')
ohne_lage = [e for e in messungen if not e['_pos']]
for e in ohne_lage:
    spiel.append(zeile(SPIEL_ART[e['art']][0], (f"{e['name']}, " if e.get('name') else '') + f"Karte {e.get('karte')} {zahl((e.get('x') or 0) * 100)} / {zahl((e.get('y') or 0) * 100)}",
                       '–', '', 'Lage nicht umrechenbar (Karte unbekannt, keine Weltkoordinaten)', e.get('anzahl') or 1))
if mess_dateien:
    zuletzt = max((e.get('zeit') or 0 for e in messungen), default=0)
    uebersicht.append(zeile('Im Spiel gemessen', f'Add-on WoWMapMessung ({len(messungen)} Messungen'
                            + (f', zuletzt {datetime.date.fromtimestamp(zuletzt):%d.%m.%Y}' if zuletzt else '') + ')', n_g, n_g_ok,
                            f'stärkste Quelle; Schwellen wie unten, Instanz-Eingänge {SCHWELLE["instanz"]} m; {n_fehlt} fehlen auf der Karte'
                            + (f'; {len(ohne_lage)} nicht umrechenbar' if ohne_lage else '')))
    bericht += ['## Im Spiel gemessen (Add-on WoWMapMessung)', '',
                'Stärkste Quelle: Position des eigenen Charakters beim Gespräch mit Geistheiler oder Gastwirt, beim Öffnen der Flugkarte, '
                'bei der Ankunft als Geist am Friedhof und zuletzt vor dem Ladebildschirm einer Instanz (Portal). '
                'Mehrere Messungen derselben Stelle sind gemittelt. Was hier stimmt, gilt als bestätigt, auch wenn andere Quellen abweichen.', '',
                zeile('Art', 'gemessen (Zone x / y)', 'Punkt auf der Karte', 'Abstand', 'Ergebnis', 'Messungen'),
                zeile('---', '---', '---', '---:', '---', '---:'), *(spiel or ['| – | keine Messungen in der Datei | | | | |']), '']
else:
    uebersicht.append(zeile('Im Spiel gemessen', 'Add-on WoWMapMessung', 0, 0, 'noch keine Messungen (WoWMapMessung.lua in WTF\\Account\\*\\SavedVariables fehlt)'))

# --- Flugpunkte gegen TaxiNodes ---------------------------------------------------------
tn = {r['ID']: r for r in rows('TaxiNodes')}
d = [(f['name'], math.dist(f['pos'], B.welt_zu_az(tn[str(f['taxi'])]['ContinentID'], float(tn[str(f['taxi'])]['Pos_0']), float(tn[str(f['taxi'])]['Pos_1']))))
     for f in O['flugpunkte']]
schlecht = [(n, a) for n, a in d if m(a) > SCHWELLE['flug']]
uebersicht.append(zeile('Flugpunkte', 'Client (TaxiNodes)', len(d), len(d) - len(schlecht), f'Median {m(sorted(a for _, a in d)[len(d) // 2])} m, höchstens {m(max(a for _, a in d))} m'))
for n, a in schlecht:
    offen.append(f'- Flugpunkt {n}: {m(a)} m neben dem Client-Punkt')

# --- Instanzen gegen Map.Corpse (Client) --------------------------------------------------
bericht +=['## Dungeons und Raids gegen den Client', '',
            'Vergleichspunkt ist der Punkt, an dem man nach einem Tod in der Instanz vor dem Eingang steht (Map.Corpse). '
            'Er liegt meist am Eingang, bei Höhlen und Bergen auch etwas davor. Neue Forever-Instanzen haben im Client keinen solchen Punkt.', '',
            zeile('Instanz', 'Abstand', 'Ergebnis', 'Gebiet am Punkt (Client)'), zeile('---', '---:', '---', '---')]
n_c = n_c_ok = 0
for r in rows('Map'):
    if r['InstanceType'] not in ('1', '2') or r['CorpseMapID'] not in ('0', '1') or float(r['Corpse_0']) == 0:
        continue
    namen = MAP_ZU.get(int(r['ID']), [r['MapName_lang']])
    for name in namen:
        if name not in pos_von:
            continue
        a = m(math.dist(pos_von[name], B.welt_zu_az(r['CorpseMapID'], float(r['Corpse_0']), float(r['Corpse_1']))))
        e = bewerte('client', name, a); n_c += 1; n_c_ok += e == 'stimmt'
        bericht.append(zeile(name, f'{a} m', e, ', '.join(gebiet(pos_von[name]))))
        if e.startswith('**'):
            offen.append(f'- {name}: {a} m neben dem Client-Eingangspunkt')
uebersicht.append(zeile('Dungeons/Raids', 'Client (Map.Corpse)', n_c, n_c_ok, f'Schwelle {SCHWELLE["client"]} m'))
bericht.append('')

# --- Instanzen gegen NaowhForever ---------------------------------------------------------
if os.path.isdir(NAOWH):
    toc = open(glob.glob(os.path.join(NAOWH, '*.toc'))[0], encoding='utf-8').read()
    ver = re.search(r'## Version:\s*(\S+)', toc)
    eing = {}
    for f in sorted(glob.glob(os.path.join(NAOWH, 'Data', 'Dungeons', '*.lua'))):
        t = open(f, encoding='utf-8').read(); k = os.path.basename(f)[:-4]
        g = re.search(r'entrance\s*=\s*\{\s*map\s*=\s*(\d+),\s*x\s*=\s*([\d.]+),\s*y\s*=\s*([\d.]+)', t)
        if g:
            eing.setdefault(NAOWH_ZU.get(k, '?' + k), []).append((k, int(g[1]), float(g[2]), float(g[3])))
    bericht += [f'## Dungeons und Raids gegen das Add-on NaowhForever {ver[1] if ver else ""}', '',
                'Bei mehreren Eingängen zu einem Kartensymbol zählt der nächste.', '',
                zeile('Instanz', 'Add-on (Zone, x / y)', 'Abstand', 'Ergebnis', 'Gebiet am Punkt (Client)'), zeile('---', '---', '---:', '---', '---')]
    n_n = n_n_ok = 0
    for name, liste in sorted(eing.items()):
        if name not in pos_von:
            offen.append(f'- Add-on-Eintrag ohne Gegenstück auf der Karte: {name.lstrip("?")}'); continue
        k, uid, x, y = min(liste, key=lambda e: math.dist(B.zone_zu_az(e[1], e[2], e[3]), pos_von[name]))
        a = m(math.dist(B.zone_zu_az(uid, x, y), pos_von[name]))
        e = bewerte('naowh', name, a); n_n += 1; n_n_ok += e == 'stimmt'
        bericht.append(zeile(name, f'{B.zonenname(uid)} {zahl(x)} / {zahl(y)}', f'{a} m', e + (f': {BEKANNT[("naowh", name)]}' if e == 'bekannt' else ''), ', '.join(gebiet(pos_von[name]))))
        if e.startswith('**'):
            offen.append(f'- {name}: {a} m neben dem Eingang laut NaowhForever ({B.zonenname(uid)} {zahl(x)} / {zahl(y)})')
    fehlt = sorted(set(pos_von) - set(eing) - {t['name'] for i in O['instanzen'] for t in i.get('teile', [])})
    uebersicht.append(zeile('Dungeons/Raids', 'Add-on NaowhForever', n_n, n_n_ok, f'Schwelle {SCHWELLE["naowh"]} m' + (f'; nicht im Add-on: {", ".join(fehlt)}' if fehlt else '')))
    bericht.append('')
else:
    uebersicht.append(zeile('Dungeons/Raids', 'Add-on NaowhForever', 0, 0, 'Add-on nicht gefunden (Pfad NAOWH im Skript)'))

# --- Geistheiler gegen Wowhead ------------------------------------------------------------
wh = json.load(open(os.path.join(PROJ, 'daten', 'roh', 'wowhead', 'geistheiler_6491.json'), encoding='utf-8'))
gruppen = []
for uid, x, y in wh['punkte']:
    for gr in gruppen:
        if gr['uid'] == uid and math.hypot(gr['x'] - x, gr['y'] - y) < 2.5:
            break
    else:
        gruppen.append({'uid': uid, 'x': x, 'y': y})
for gr in gruppen:
    gr['pos'] = B.zone_zu_az(gr['uid'], gr['x'], gr['y'])
uns = O['geistheiler']
treffer = [min(math.dist(g['pos'], gr['pos']) for gr in gruppen) for g in uns]
ohne_wh = [g for g, a in zip(uns, treffer) if m(a) > SCHWELLE['geist']]
fehlen = [gr for gr in gruppen if gr['pos'] and min(math.dist(g['pos'], gr['pos']) for g in uns) * M_PRO_PX > SCHWELLE['geist']]
uebersicht.append(zeile('Geistheiler', f'Wowhead Forever (Stand {datetime.date.fromisoformat(wh["abgerufen"]):%d.%m.%Y})', len(uns), len(uns) - len(ohne_wh),
                        f'Median {m(sorted(treffer)[len(treffer) // 2])} m; {len(fehlen)} Wowhead-Punkte fehlen auf der Karte'))
geist_gemessen = [e['_pos'] for e in messungen if e['_pos'] and e['art'] in ('geistheiler', 'friedhof')]
bericht += ['## Geistheiler, die Wowhead kennt und die Karte nicht', '',
            'Alle liegen in alten Zonen, die Leatrix Maps abdeckt, und fehlen dort. Ob sie im Spiel stehen (oder nur bei Ereignissen), ist offen, '
            'bis die Spalte „im Spiel“ eine Messung zeigt.', '',
            zeile('Zone', 'x / y', 'Gebiet (Client)', 'im Spiel'), zeile('---', '---', '---', '---')]
wh_bestaetigt = 0
for gr in fehlen:
    a = min((m(math.dist(gr['pos'], p)) for p in geist_gemessen), default=None)
    ok = a is not None and a <= SCHWELLE['geist']
    wh_bestaetigt += ok
    bericht.append(zeile(B.zonenname(gr['uid']), f"{zahl(gr['x'])} / {zahl(gr['y'])}", ', '.join(gebiet(gr['pos'])),
                         f'**gemessen ({a} m) – fehlt auf der Karte**' if ok else '–'))
for g in ohne_wh:
    if ('geist', tuple(g['pos'])) not in BESTAETIGT:
        offen.append(f'- Geistheiler in {g["zone"]} ohne Wowhead-Gegenstück')
bericht.append('')

# --- Gasthäuser gegen Rastgebiet-Auslöser -------------------------------------------------
trig = [B.welt_zu_az(r['ContinentID'], float(r['Pos_0']), float(r['Pos_1'])) for r in rows('AreaTrigger') if r['ContinentID'] in ('0', '1')]
trig = [p for p in trig if p]
staedte = {h['id'] for h in O['hauptstaedte']}
neu_z = set(ERG.get('neue_zonen', []))
g_ok, g_stadt, g_neu, g_ab = [], [], [], []
for g in O['gasthaeuser']:
    a = m(min(math.dist(g['pos'], p) for p in trig))
    if a <= SCHWELLE['gast']:
        g_ok.append(a)
    elif g['zone_id'] in staedte:
        g_stadt.append(g)
    elif g['zone_id'] in neu_z or g.get('neu'):  # neu in Forever: der Client hat dafür keinen Auslöser
        g_neu.append(g)
    else:
        g_ab.append((g, a))
        if ('gast', g['name']) not in BESTAETIGT:
            offen.append(f'- Gasthaus {g["name"]} ({g["zone"]}): {a} m neben dem nächsten Rastgebiet-Auslöser')
uebersicht.append(zeile('Gasthäuser', 'Client (Rastgebiet-Auslöser)', len(O['gasthaeuser']), len(g_ok),
                        f'{len(g_stadt)} in Hauptstädten (ganze Stadt ist Rastgebiet), {len(g_neu)} neu in Forever ohne Auslöser im Client: nur Add-on und Wowhead'))
einzeln = [g for g in g_neu if 'NaowhForever' not in g.get('quelle', '') or 'nicht in NaowhForever' in g.get('quelle', '')]
erledigt = [f'Gasthaus {g["name"]} ({g["zone"]})' for g in einzeln if ('gast', g['name']) in BESTAETIGT]
einzeln = [f'{g["name"]} ({g["zone"]})' for g in einzeln if ('gast', g['name']) not in BESTAETIGT]

# --- ergänzte Orte gegen das Gelände ------------------------------------------------------
o_ok, o_nah, o_ohne = [], [], []
for o in ERG.get('orte', []):
    p = B.zone_zu_az(*o['zonenpos']) if 'zonenpos' in o else B.welt_zu_az(str(o['welt'][0]), o['welt'][1], o['welt'][2])
    namen = {o['name'], o.get('name_client') or o['name']}
    if namen & set(gebiet(p)):
        o_ok.append(o['name'])
    elif namen & set(gebiet(p, 3)):
        o_nah.append(o['name'])
    elif not gebiet(p, 3):
        o_ohne.append(o['name'])
    else:
        offen.append(f'- Ort {o["name"]}: Gelände heißt dort {", ".join(gebiet(p))}')
uebersicht.append(zeile('Ergänzte Orte', 'Client (Gelände-Gebiet)', len(ERG.get('orte', [])), len(o_ok) + len(o_nah),
                        (f'{len(o_nah)} knapp daneben ({", ".join(o_nah)}); ' if o_nah else '') + (f'ohne Gelände im Export: {", ".join(o_ohne)}' if o_ohne else '')))

# --- Client-Build -------------------------------------------------------------------------
build = f'Daten aus Client-Build {B.BUILD}.'
if '--build' in sys.argv:
    req = urllib.request.Request('https://wago.tools/api/builds', headers={'User-Agent': 'wow-map-pruefung'})
    neu = json.load(urllib.request.urlopen(req, timeout=60))['wowf'][0]['version']
    if neu == B.BUILD:
        build += ' Auf wago.tools ist kein neuerer Build.'
    else:
        tmp = tempfile.mkdtemp(); anders = []
        for f in sorted(os.listdir(DB)):
            t = f[:-4]
            req = urllib.request.Request(f'https://wago.tools/db2/{t}/csv?build={neu}&locale=deDE', headers={'User-Agent': 'wow-map-pruefung'})
            if urllib.request.urlopen(req, timeout=120).read() != open(os.path.join(DB, f), 'rb').read():
                anders.append(t)
        build += f' **Neuer Build {neu} auf wago.tools**; geänderte Tabellen: {", ".join(anders) or "keine"}.'
        offen.append(f'- Neuer Client-Build {neu}: geänderte Tabellen {", ".join(anders) or "keine"}')

# --- Bericht ------------------------------------------------------------------------------
ungefaehr = [i['name'] for i in O['instanzen'] if i.get('ungefaehr')]
for n in ungefaehr:
    if ('instanz', n) in BESTAETIGT:
        offen.append(f'- {n}: Eingang im Spiel bestätigt ({BESTAETIGT[("instanz", n)]} m); Kennzeichen „ungefähr“ in ergaenzungen.json entfernen')
        erledigt.append(f'Eingang {n}')
ungefaehr = [n for n in ungefaehr if ('instanz', n) not in BESTAETIGT]
heute = datetime.date.today()
kopf = [f'# Lageprüfung der Karte ({heute:%d.%m.%Y})', '',
        f'Erzeugt von `werkzeuge/pruefe_lage.py`. {build} Abstände in Metern (= Yards im Spiel).', '',
        zeile('Ebene', 'geprüft gegen', 'Punkte', 'stimmen', 'Bemerkung'), zeile('---', '---', '---:', '---:', '---'), *uebersicht, '',
        '## Offen', '', *(offen or ['- keine neuen Abweichungen']), '',
        '## Im Spiel nachsehen', '',
        f'- Lage ungefähr markiert: {", ".join(ungefaehr) or "keine"}',
        '- Insel Zephras: eigene Weltkarte, auf Azeroth nur schematisch eingesetzt',
        *([f'- Geistheiler aus der Tabelle unten (nur Wowhead)' + (f', davon {wh_bestaetigt} im Spiel gemessen' if wh_bestaetigt else '')]
          if len(fehlen) > wh_bestaetigt else []),
        *([f'- Gasthäuser, die nur eine Quelle kennt: {", ".join(einzeln)}'] if einzeln else []),
        *([f'- Im Spiel bestätigt (erledigt): {", ".join(erledigt)}'] if erledigt else []),
        '- Messen beim Spielen: Add-on `werkzeuge/addon/WoWMapMessung` (TECHNIK.md, Abschnitt „Lageprüfung“)', '']
ziel = sys.argv[sys.argv.index('--bericht') + 1] if '--bericht' in sys.argv else os.path.join(PROJ, 'recherche', f'lagepruefung_{heute:%Y-%m-%d}.md')
open(ziel, 'w', encoding='utf-8').write('\n'.join(kopf + bericht))
print('\n'.join(kopf[4:4 + len(uebersicht) + 2]))
print(f'{len(offen)} offene Punkte → {os.path.relpath(ziel, PROJ)}')
