"""Prüft die Lage der Kartenpunkte gegen unabhängige Forever-Quellen und schreibt
recherche/lagepruefung_<JJJJ-MM-TT>.md.

Aufruf:  python werkzeuge/pruefe_lage.py           (nach baue_daten.py)
         python werkzeuge/pruefe_lage.py --build   (zusätzlich: gibt es einen neueren Client auf wago.tools?)

Vergleiche (Abstände in Metern = Yards im Spiel, 1 Kartenpixel ≈ 44,7 Meter):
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
NAOWH = r'D:\Spiele\World of Warcraft\_forever_\Interface\AddOns\NaowhForever_DungeonJournal'
M_PRO_PX = 44.7
SCHWELLE = {'flug': 50, 'client': 350, 'naowh': 150, 'geist': 90, 'gast': 70}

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
}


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


def bewerte(art, name, abstand):
    if abstand <= SCHWELLE[art]:
        return 'stimmt'
    return 'bekannt' if (art, name) in BEKANNT else '**neu – prüfen**'


bericht, uebersicht, offen = [], [], []

# --- Flugpunkte gegen TaxiNodes ---------------------------------------------------------
tn = {r['ID']: r for r in rows('TaxiNodes')}
d = [(f['name'], math.dist(f['pos'], B.welt_zu_az(tn[str(f['taxi'])]['ContinentID'], float(tn[str(f['taxi'])]['Pos_0']), float(tn[str(f['taxi'])]['Pos_1']))))
     for f in O['flugpunkte']]
schlecht = [(n, a) for n, a in d if m(a) > SCHWELLE['flug']]
uebersicht.append(zeile('Flugpunkte', 'Client (TaxiNodes)', len(d), len(d) - len(schlecht), f'Median {m(sorted(a for _, a in d)[len(d) // 2])} m, höchstens {m(max(a for _, a in d))} m'))
for n, a in schlecht:
    offen.append(f'- Flugpunkt {n}: {m(a)} m neben dem Client-Punkt')

# --- Instanzen gegen Map.Corpse (Client) --------------------------------------------------
pos_von = {i['name']: i['pos'] for i in O['instanzen']}
pos_von.update({t['name']: i['pos'] for i in O['instanzen'] for t in i.get('teile', [])})
bericht += ['## Dungeons und Raids gegen den Client', '',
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
bericht += ['## Geistheiler, die Wowhead kennt und die Karte nicht', '',
            'Alle liegen in alten Zonen, die Leatrix Maps abdeckt, und fehlen dort. Ob sie im Spiel stehen (oder nur bei Ereignissen), ist offen.', '',
            zeile('Zone', 'x / y', 'Gebiet (Client)'), zeile('---', '---', '---')]
for gr in fehlen:
    bericht.append(zeile(B.zonenname(gr['uid']), f"{zahl(gr['x'])} / {zahl(gr['y'])}", ', '.join(gebiet(gr['pos']))))
for g in ohne_wh:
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
        g_ab.append((g, a)); offen.append(f'- Gasthaus {g["name"]} ({g["zone"]}): {a} m neben dem nächsten Rastgebiet-Auslöser')
uebersicht.append(zeile('Gasthäuser', 'Client (Rastgebiet-Auslöser)', len(O['gasthaeuser']), len(g_ok),
                        f'{len(g_stadt)} in Hauptstädten (ganze Stadt ist Rastgebiet), {len(g_neu)} neu in Forever ohne Auslöser im Client: nur Add-on und Wowhead'))
einzeln = [f'{g["name"]} ({g["zone"]})' for g in g_neu if 'NaowhForever' not in g.get('quelle', '') or 'nicht in NaowhForever' in g.get('quelle', '')]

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
heute = datetime.date.today()
kopf = [f'# Lageprüfung der Karte ({heute:%d.%m.%Y})', '',
        f'Erzeugt von `werkzeuge/pruefe_lage.py`. {build} Abstände in Metern (= Yards im Spiel).', '',
        zeile('Ebene', 'geprüft gegen', 'Punkte', 'stimmen', 'Bemerkung'), zeile('---', '---', '---:', '---:', '---'), *uebersicht, '',
        '## Offen', '', *(offen or ['- keine neuen Abweichungen']), '',
        '## Im Spiel nachsehen', '',
        f'- Lage ungefähr markiert: {", ".join(ungefaehr) or "keine"}',
        '- Insel Zephras: eigene Weltkarte, auf Azeroth nur schematisch eingesetzt',
        '- Geistheiler aus der Tabelle unten (nur Wowhead)',
        *([f'- Gasthäuser, die nur eine Quelle kennt: {", ".join(einzeln)}'] if einzeln else []), '']
ziel = os.path.join(PROJ, 'recherche', f'lagepruefung_{heute:%Y-%m-%d}.md')
open(ziel, 'w', encoding='utf-8').write('\n'.join(kopf + bericht))
print('\n'.join(kopf[4:4 + len(uebersicht) + 2]))
print(f'{len(offen)} offene Punkte → {os.path.relpath(ziel, PROJ)}')
