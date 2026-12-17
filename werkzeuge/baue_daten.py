"""Baut docs/daten/orte.js (window.ORTE) aus Client-Tabellen (DB2, Build 1.60.1.71346, deDE),
Leatrix-Maps-Fakten (daten/abgeleitet/leatrix.json) und redaktionellen Ergänzungen (daten/ergaenzungen.json).

Alle Positionen in Azeroth-Pixeln (1002 x 668), passend zu docs/daten/karten.js.
"""
import csv, json, os, math, re

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
DB = os.path.join(PROJ, 'daten', 'roh', 'db2')
W, H = 1002, 668
BUILD = '1.60.1.71346'



# --- Deutsche Namen (daten/deutsche_namen.json) ---------------------------------
_NAMEN = json.load(open(os.path.join(PROJ, 'daten', 'deutsche_namen.json'), encoding='utf-8'))
DN = _NAMEN['ersetzen']                      # Beschluss 09.12.2026: nur Sturmwind, sonst Client-Namen
_DN = sorted(DN.items(), key=lambda kv: -len(kv[0]))
_ALT = sorted(_NAMEN.get('alte_namen', {}).items(), key=lambda kv: -len(kv[0]))   # alte deutsche Namen, nur für die Suche
def ersetze(t, paare):
    for alt, neu in paare:
        vor = r'(?<![\wÄÖÜäöüß])' if alt[0].isalnum() else ''
        t = re.sub(vor + re.escape(alt) + r'(?![\wÄÖÜäöüß])', neu, t)
    return t
def deutsch_text(t):
    t = ersetze(t, _ZURUECK)   # alte deutsche Namen aus Leatrix/Ergänzungen -> Client-Name (z. B. Düstermarschen)
    t = ersetze(t, _DN)
    # Grammatik: Leatrix hängt Gebietsnamen mit Artikel an „nach“ („Boot nach Der Hafen von Menethil“)
    t = re.sub(r'\bnach (Der|Das) ', 'zum ', t)
    t = re.sub(r'\bnach Die ', 'zur ', t)
    return t
def deutsch(o, schluessel=None):
    """Ersetzt Namen laut 'ersetzen' in allen Texten; der Client-Name bleibt als name_client für die Suche.
    Alte deutsche Namen ('alte_namen', z. B. Eisenschmiede für Ironforge) kommen als name_alt dazu, nur für die Suche."""
    if isinstance(o, dict):
        neu = {k: deutsch(v, k) for k, v in o.items()}
        if isinstance(o.get('name'), str):
            if neu['name'] != o['name']:
                neu['name_client'] = o['name']
            alt = ersetze(neu['name'], _ALT)
            if alt != neu['name']:
                neu['name_alt'] = alt
        return neu
    if isinstance(o, list):
        return [deutsch(v, schluessel) for v in o]
    if isinstance(o, str) and schluessel not in ('bild', 'quelle', 'leatrix', 'name_client', 'name_alt'):
        return deutsch_text(o)
    return o

def rows(t):
    return list(csv.DictReader(open(os.path.join(DB, t + '.csv'), encoding='utf-8')))


def lade_js(pfad, var):
    s = open(pfad, encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


K = lade_js(os.path.join(PROJ, 'docs', 'daten', 'karten.js'), 'KARTEN')
GEGNERSTUFEN = json.load(open(os.path.join(PROJ, 'daten', 'zonen_questlevel.json'), encoding='utf-8'))   # Questlevel je Zone (werkzeuge/pruefe_questlevel.py)
LX = json.load(open(os.path.join(PROJ, 'daten', 'abgeleitet', 'leatrix.json'), encoding='utf-8'))
ERG = json.load(open(os.path.join(PROJ, 'daten', 'ergaenzungen.json'), encoding='utf-8'))

uimaps = {r['ID']: r for r in rows('UiMap')}
for _e in K['zonen'] + K['staedte'] + K['kontinente']:   # Namen frisch aus dem Client (karten.js ist schon eingedeutscht)
    _e['name'] = uimaps[str(_e['id'])]['Name_lang']
# Rückweg alt -> Client nur, wo der alte Name nicht selbst in einem Client-Namen steckt
# („Tempel von Atal'Hakkar“ steckt in „Der Tempel von Atal'Hakkar“, einem Gebiet in den Sümpfen des Elends)
_CN = {r[f] for tab, f in (('AreaTable', 'AreaName_lang'), ('AreaPOI', 'Name_lang'), ('UiMap', 'Name_lang'),
                           ('TaxiNodes', 'Name_lang'), ('Map', 'MapName_lang')) for r in rows(tab) if r.get(f)}
_ZURUECK = sorted(((a, c) for c, a in _NAMEN.get('alte_namen', {}).items() if not any(a.strip(', ') in n for n in _CN)),
                  key=lambda kv: -len(kv[0]))
rects = {str(e['id']): e['rect'] for e in K['zonen'] + K['staedte'] + K['kontinente']}
az = {r['MapID']: r for r in rows('UiMapAssignment') if r['UiMapID'] == '947'}


def zone_zu_az(uimap, x, y):
    r = rects.get(str(uimap))
    if not r or x is None or y is None:
        return None
    return [round(r[0] + x / 100 * r[2], 2), round(r[1] + y / 100 * r[3], 2)]


def welt_zu_az(mapid, x, y):
    a = az.get(str(mapid))
    if not a:
        return None
    f = lambda k: float(a[k])
    u = f('UiMin_0') + (f('Region_4') - y) / (f('Region_4') - f('Region_1')) * (f('UiMax_0') - f('UiMin_0'))
    v = f('UiMin_1') + (f('Region_3') - x) / (f('Region_3') - f('Region_0')) * (f('UiMax_1') - f('UiMin_1'))
    return [round(u * W, 2), round(v * H, 2)]


def zonenname(uimap):
    u = uimaps.get(str(uimap))
    return u['Name_lang'] if u else None


def fraktion_zone(uimap):
    """FactionGroupMask der Zone (AreaTable über UiMapAssignment.AreaID): 2 = Allianz, 4 = Horde."""
    a = next((r for r in rows('UiMapAssignment') if r['UiMapID'] == str(uimap)), None)
    if not a:
        return 'umkaempft'
    at = next((r for r in rows('AreaTable') if r['ID'] == a['AreaID']), None)
    m = int(at['FactionGroupMask']) if at else 0
    return {2: 'allianz', 4: 'horde'}.get(m, 'umkaempft')


def schwerpunkt(bild):
    from PIL import Image
    im = Image.open(os.path.join(PROJ, 'docs', bild)).getchannel('A').resize((100, 67))
    sx = sy = n = 0
    for y in range(67):
        for x in range(100):
            if im.getpixel((x, y)) > 200:
                sx += x; sy += y; n += 1
    return (sx / n / 100, sy / n / 67) if n else (0.5, 0.5)


MAHLSTROM = (500.0, 335.0)   # Mitte des Mahlstroms in Azeroth-Pixeln (wie stil_holzkarte.py)


def gegenlaeufig(a, b):
    """True, wenn die Richtungen der Strecken a und b (je zwei Punkte) mehr als 90° auseinanderliegen. So entsteht
    am Übergang Spielweg → Ladebildschirm-Linie kein spitzer Knick (z. B. Auberdine: Hafenausfahrt nach Südwesten,
    Linie nach Nordwesten)."""
    if len(a) < 2 or len(b) < 2:
        return False
    return (a[1][0] - a[0][0]) * (b[1][0] - b[0][0]) + (a[1][1] - a[0][1]) * (b[1][1] - b[0][1]) < 0


def fahrabschnitte():
    """Fahrwege der Schiffe und Zeppeline aus dem Forever-Client, je Abschnitt von Halt zu Halt.

    TaxiPathNode: Weg im Spiel; Knoten mit Delay > 0 sind die Halte (liegen genau auf den Leatrix-Anlegern).
    LoadingScreenTaxiSplines: die rote Linie des Ladebildschirms für die Fahrt zwischen den Kontinenten
    (Bein k = k-ter Kontinentwechsel in Knotenreihenfolge; Locx/Locy 0..1 im Azeroth-Kartenraum, y von unten gezählt).
    Die Ladebildschirm-Linie beginnt meist am Anleger. Beginnt sie erst draußen auf See, verbinden die Spielknoten
    Anleger und Linie; sonst (oder wenn die Hafenausfahrt der Linie entgegenläuft) entfallen sie, damit kein Zickzack
    entsteht."""
    aus = set(ERG.get('transportwege', {}).get('nicht_genutzt', {}))
    spl = {}
    for r in rows('LoadingScreenTaxiSplines'):
        spl[(r['PathID'], int(r['LegIndex']))] = [[round(float(r[f'Locx_{i}']) * W, 2), round((1 - float(r[f'Locy_{i}'])) * H, 2)]
                                                  for i in range(10) if float(r[f'Locx_{i}']) or float(r[f'Locy_{i}'])]
    knoten = {}
    for p in rows('TaxiPathNode'):
        knoten.setdefault(p['PathID'], []).append(p)
    abschnitte = []
    for pid, ns in knoten.items():
        if pid in aus:
            continue
        ns.sort(key=lambda p: int(p['NodeIndex']))
        n = len(ns)
        pos = [welt_zu_az(p['ContinentID'], float(p['Loc_0']), float(p['Loc_1'])) if p['ContinentID'] in ('0', '1') else None
               for p in ns]
        halte = []
        for i in range(n):
            if int(ns[i]['Delay'] or 0) > 0 and pos[i] and not (halte and math.dist(pos[halte[-1]], pos[i]) < 1):
                halte.append(i)
        if len(halte) > 2 and math.dist(pos[halte[0]], pos[halte[-1]]) < 1:
            halte.pop()                                   # Rundfahrt endet am ersten Halt
        if len(halte) < 2:
            continue
        wechsel = [i for i in range(n) if ns[i]['ContinentID'] != ns[(i + 1) % n]['ContinentID']]
        for nr, s in enumerate(halte):
            t, laeufe, i = halte[(nr + 1) % len(halte)], [[pos[s]]], s
            beine = []
            while i != t:
                j = (i + 1) % n
                if i in wechsel:
                    beine.append(wechsel.index(i))
                    laeufe.append([])
                if pos[j]:
                    laeufe[-1].append(pos[j])
                i = j
            if not beine:
                linie = laeufe[0]
            elif len(beine) == 1 and (pid, beine[0]) in spl and laeufe[0] and laeufe[1]:
                ab, an, sp = laeufe[0], laeufe[1], list(spl[(pid, beine[0])])
                if math.dist(sp[0], ab[0]) < math.dist(sp[0], ab[-1]) or gegenlaeufig(ab[-2:], sp[:2]):
                    ab, sp = ab[:1], sp[1:]               # Linie beginnt am Anleger
                elif math.dist(sp[0], ab[-1]) < 8:
                    sp = sp[1:]
                if math.dist(sp[-1], an[-1]) < math.dist(sp[-1], an[0]) or gegenlaeufig(sp[-2:], an[:2]):
                    an, sp = an[-1:], sp[:-1]             # Linie endet am Anleger
                elif math.dist(sp[-1], an[0]) < 8:
                    sp = sp[:-1]
                linie = ab + sp + an
            else:
                continue
            abschnitte.append({'pfad': pid, 'nr': nr, 'linie': linie, 'ladebildschirm': bool(beine)})
    return abschnitte


def bogen_abstand(a, b, punkt, n=60):
    """Kleinster Abstand des Bogens a → b (wie app.js: Kontrollpunkt 15 % seitlich) zu einem Punkt."""
    mx, my, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]
    c = (mx - dy * 0.15, my + dx * 0.15)
    return min(math.dist(((1 - f) ** 2 * a[0] + 2 * (1 - f) * f * c[0] + f * f * b[0],
                          (1 - f) ** 2 * a[1] + 2 * (1 - f) * f * c[1] + f * f * b[1]), punkt) for f in (k / n for k in range(n + 1)))


def setze_fahrwege(linien):
    """Schiffs- und Zeppelinlinien folgen ihrem Fahrweg aus dem Client (fahrabschnitte). Hin- und Rückweg weichen
    leicht ab; gezeichnet wird ein Abschnitt je Verbindung (ergaenzungen.json, transportwege.abschnitt; sonst der erste).
    Linien ohne Fahrweg (Himmelsschneider zur Insel Zephras, deren Lage schematisch ist) bleiben Bögen und biegen
    vom Mahlstrom weg."""
    abschnitte, wahl = fahrabschnitte(), ERG.get('transportwege', {}).get('abschnitt', {})
    for l in linien:
        if l['art'] not in ('boot', 'zeppelin'):
            continue
        a, b = l['linie'][0], l['linie'][-1]
        kand = []
        for x in abschnitte:
            v, z = x['linie'][0], x['linie'][-1]
            d = min(math.dist(v, a) + math.dist(z, b), math.dist(v, b) + math.dist(z, a))
            if d < 12:
                kand.append((d, x))
        if kand:
            pfad = min(kand, key=lambda dx: dx[0])[1]['pfad']
            eigene = [x for _, x in kand if x['pfad'] == pfad]
            x = next((x for x in eigene if x['nr'] == wahl.get(pfad)), eigene[0])
            l['linie'] = x['linie']
            l['verlauf'] = (f"Forever-Client: Fahrweg (TaxiPathNode, Pfad {pfad})"
                            + (', über das Meer die Route des Ladebildschirms (LoadingScreenTaxiSplines)' if x['ladebildschirm'] else ''))
        elif len(l['linie']) == 2 and bogen_abstand(a, b, MAHLSTROM) < 80 and bogen_abstand(b, a, MAHLSTROM) > bogen_abstand(a, b, MAHLSTROM):
            l['linie'] = [b, a]


def insel_huellen():
    """Je Spalte (Karten-Pixel) die oberste und unterste deckende Stelle der schematisch gesetzten Zonen (Insel Zephras)."""
    from PIL import Image
    huellen = []
    for z in K['zonen']:
        if not z.get('schematisch'):
            continue
        im = Image.open(os.path.join(PROJ, 'docs', z['bild'])).convert('RGBA').split()[3]
        r, (bw, bh) = z['rect'], im.size
        spalten = {}
        for u in range(bw):
            ys = [v for v in range(bh) if im.getpixel((u, v)) > 40]
            if ys:
                spalten[round(r[0] + (u + .5) / bw * r[2])] = (r[1] + ys[0] / bh * r[3], r[1] + ys[-1] / bh * r[3])
        huellen.append(spalten)
    return huellen


def weiche_inseln(linien, rand=9, reichweite=22):
    """Schiffs- und Zeppelinwege laufen an der schematisch gesetzten Insel Zephras vorbei (unter ihr, oder über ihr, wenn das
    kürzer ist). Die Himmelsschneider enden dort und bleiben unberührt."""
    huellen = insel_huellen()
    for l in linien:
        if l['art'] not in ('boot', 'zeppelin') or len(l['linie']) < 3 or 'Zephras' in l['name']:
            continue
        dicht = []
        for a, b in zip(l['linie'], l['linie'][1:]):
            n = max(1, int(math.dist(a, b) / 3))
            dicht += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        dicht.append(l['linie'][-1])
        for sp in huellen:
            def grenzen(x):
                c = [sp[k] for k in range(round(x) - rand, round(x) + rand + 1) if k in sp]
                return (min(t for t, _ in c), max(u for _, u in c)) if c else None
            treffer = [(x, g) for x, y in dicht if (g := grenzen(x)) and g[0] - rand < y < g[1] + rand]
            if not treffer:
                continue
            unten = [0.0] * len(dicht)
            oben = [0.0] * len(dicht)
            for i, (x, y) in enumerate(dicht):
                g = grenzen(x)
                if g:
                    unten[i] = max(0.0, g[1] + rand - y)
                    oben[i] = min(0.0, g[0] - rand - y)

            def glaette(d):   # sanfter Übergang: die Verschiebung klingt über „reichweite“ Punkte hin ab
                return [max(d[j] * (1 - abs(j - i) / reichweite) for j in range(max(0, i - reichweite), min(len(d), i + reichweite + 1)))
                        if max(d) > 0 else
                        min(d[j] * (1 - abs(j - i) / reichweite) for j in range(max(0, i - reichweite), min(len(d), i + reichweite + 1)))
                        for i in range(len(d))]
            u, o = glaette(unten), glaette(oben)
            d = u if sum(map(abs, u)) <= sum(map(abs, o)) else o
            dicht = [(x, y + d[i]) for i, (x, y) in enumerate(dicht)]
            l['verlauf'] = l.get('verlauf', '') + '; an der schematisch gesetzten Insel Zephras vorbeigeführt'
        l['linie'] = [dicht[i] for i in range(0, len(dicht), 4)] + [dicht[-1]]
        l['linie'] = [[round(x, 2), round(y, 2)] for x, y in l['linie']]


def weiche_mahlstrom(linien, radius=120, reichweite=22):
    """Schiffs- und Zeppelinwege südlich der Mahlstrom-Mitte laufen außen herum (Abstand mindestens „radius“),
    damit sie den Strudel nicht streifen. Der Übergang klingt über „reichweite“ Punkte ab."""
    for l in linien:
        if l['art'] not in ('boot', 'zeppelin') or len(l['linie']) < 3 or 'Zephras' in l['name']:
            continue
        dicht = []
        for a, b in zip(l['linie'], l['linie'][1:]):
            n = max(1, int(math.dist(a, b) / 3))
            dicht += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        dicht.append(l['linie'][-1])
        zu_nah = [max(0.0, radius - math.dist(p, MAHLSTROM)) if p[1] > MAHLSTROM[1] else 0.0 for p in dicht]
        if not any(zu_nah):
            continue
        d = [max(zu_nah[j] * (1 - abs(j - i) / reichweite) for j in range(max(0, i - reichweite), min(len(dicht), i + reichweite + 1)))
             for i in range(len(dicht))]
        neu = []
        for (x, y), v in zip(dicht, d):
            ax, ay = x - MAHLSTROM[0], y - MAHLSTROM[1]
            r = math.hypot(ax, ay) or 1.0
            neu.append((x + ax / r * v, y + ay / r * v))
        l['verlauf'] = l.get('verlauf', '') + '; am Mahlstrom außen vorbeigeführt'
        l['linie'] = [[round(x, 2), round(y, 2)] for x, y in [neu[i] for i in range(0, len(neu), 4)] + [neu[-1]]]


TITEL_UNTEN = 68   # Unterkante des Gildennamens oben im Meer (app.js, baueDeko: y 50, Schrift 32) plus Abstand


def weiche_titel(linien, reichweite=22):
    """Schiffs- und Zeppelinwege laufen nicht durch den Gildennamen oben auf der Karte: Was höher als TITEL_UNTEN liegt
    (x 200 … 800), wird sanft nach unten geschoben."""
    for l in linien:
        if l['art'] not in ('boot', 'zeppelin') or len(l['linie']) < 3:
            continue
        dicht = []
        for a, b in zip(l['linie'], l['linie'][1:]):
            n = max(1, int(math.dist(a, b) / 3))
            dicht += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        dicht.append(l['linie'][-1])
        z = [max(0.0, TITEL_UNTEN - y) if 200 < x < 800 else 0.0 for x, y in dicht]
        if not any(z):
            continue
        d = [max(z[j] * (1 - abs(j - i) / reichweite) for j in range(max(0, i - reichweite), min(len(dicht), i + reichweite + 1)))
             for i in range(len(dicht))]
        neu = [(x, y + v) for (x, y), v in zip(dicht, d)]
        l['verlauf'] = l.get('verlauf', '') + '; unter dem Gildennamen oben auf der Karte geführt'
        l['linie'] = [[round(x, 2), round(y, 2)] for x, y in [neu[i] for i in range(0, len(neu), 4)] + [neu[-1]]]


def main():
    q_client = f'Spielclient WoW Forever {BUILD} (deDE)'
    q_lx = LX['quelle']
    O = {'stand': ERG['stand'], 'quellen': {'client': q_client, 'leatrix': q_lx, 'zonenstufen': GEGNERSTUFEN['_quelle'] + '. ' + GEGNERSTUFEN['_regel']}, 'zonen': [], 'hauptstaedte': [],
         'siedlungen': [], 'instanzen': [], 'flugpunkte': [], 'flugrouten': [], 'reisen': [], 'geistheiler': []}

    # --- Zonen ---------------------------------------------------------------
    for z in K['zonen']:
        st = LX['stufen'].get(str(z['id']), {})
        gs = GEGNERSTUFEN['zonen'].get(str(z['id']))   # Questlevel der Zone (einheitlich für alle Zonen)
        cx, cy = schwerpunkt(z['bild'])
        r = z['rect']
        O['zonen'].append({'id': z['id'], 'name': z['name'], 'kontinent': z['kontinent'],
                           'stufe': gs['stufe'] if gs else None,
                           **({'stufe_hinweis': GEGNERSTUFEN['_ohne_angabe'][str(z['id'])]} if str(z['id']) in GEGNERSTUFEN['_ohne_angabe'] else {}),
                           'angeln': st.get('angeln'), 'fraktion': fraktion_zone(z['id']),
                           'label': [round(r[0] + cx * r[2], 2), round(r[1] + cy * r[3], 2)],
                           'neu': z['id'] in ERG['neue_zonen'], 'schematisch': z.get('schematisch', False)})

    # --- Hauptstädte -----------------------------------------------------------
    # Symbol auf der Stadtmarke der Weltkarte im Spiel (AreaPOI Icon 5), nicht in der Mitte der Stadtkarte
    marken = {p['Name_lang']: welt_zu_az(p['ContinentID'], float(p['Pos_0']), float(p['Pos_1']))
              for p in rows('AreaPOI') if p['Icon'] == '5'}
    for s in K['staedte']:
        r = s['rect']
        fr = ERG['hauptstaedte'][str(s['id'])]
        O['hauptstaedte'].append({'id': s['id'], 'name': s['name'], 'fraktion': fr,
                                  'pos': marken[s.get('name_client', s['name'])], 'bild': s['bild'], 'rect': r})

    # --- Siedlungen (AreaPOI: 4 = Ort, 6 = Dorf; 5 = Hauptstadt wird oben behandelt) ---
    for p in rows('AreaPOI'):
        if p['Icon'] not in ('4', '6') or p['ContinentID'] not in ('0', '1'):
            continue
        pos = welt_zu_az(p['ContinentID'], float(p['Pos_0']), float(p['Pos_1']))
        O['siedlungen'].append({'name': p['Name_lang'], 'pos': pos, 'gross': p['Icon'] == '4'})
    # Ergänzte Orte (neue Zonen ohne Ortsmarken, Hafen von Stormwind) – Herleitung in ERG['orte_hinweis']
    for o in ERG.get('orte', []):
        pos = zone_zu_az(*o['zonenpos']) if 'zonenpos' in o else welt_zu_az(str(o['welt'][0]), o['welt'][1], o['welt'][2])
        if not pos:
            raise SystemExit('Ort ohne Kartenfläche: ' + o['name'])
        O['siedlungen'].append({'name': o['name'], 'pos': pos, 'gross': o.get('gross', False), 'neu': o.get('neu', False)})

    # --- Instanzen ---------------------------------------------------------------
    lx_inst = [e for e in LX['symbole'] if e['typ'] in ('Dungeon', 'Raid', 'Dunraid')]
    enc = [r for r in rows('DungeonEncounter') if r['DifficultyID'] == '0']
    # Stufen der Gruppensuche (GroupFinderActivity; Kategorie 2 = Dungeons, 114 = Schlachtzüge).
    # Einträge doppelter Namen in 114 stammen aus Season of Discovery – die Dungeon-Kategorie hat Vorrang.
    gfa = {}
    for r in sorted(rows('GroupFinderActivity'), key=lambda r: r['GroupFinderCategoryID'] != '2'):
        if r['GroupFinderCategoryID'] in ('2', '114'):
            gfa.setdefault(r['FullName_lang'], [int(r['MinLevel']), int(r['MaxLevelSuggestion'])])

    def gs_stufe(namen):
        namen = [namen] if isinstance(namen, str) else namen
        fehlt = [n for n in namen if n not in gfa]
        if fehlt:
            raise SystemExit('Gruppensuche-Eintrag fehlt: ' + ', '.join(fehlt))
        return [min(gfa[n][0] for n in namen), max(gfa[n][1] for n in namen)]
    q_gs = q_client + ' (Gruppensuche, GroupFinderActivity)'
    for i in ERG['instanzen']:
        e = None
        if i.get('leatrix'):
            e = next((x for x in lx_inst if x['name'] == i['leatrix']), None)
            if not e:
                raise SystemExit('Leatrix-Eintrag fehlt: ' + i['leatrix'])
        pos = zone_zu_az(e['karte'], e['x'], e['y']) if e else None
        quelle = q_lx if e else None
        if i.get('welt'):
            m, x, y = i['welt']
            pos, quelle = welt_zu_az(m, x, y), q_client + ' – ' + i.get('quelle_welt', '')
        if i.get('zonenpos'):
            uid, x, y = i['zonenpos']
            pos, quelle = zone_zu_az(uid, x, y), i.get('quelle', 'Dungeon- & Raid-Atlas (Team)')
        eintrag = {k: v for k, v in i.items() if k not in ('leatrix', 'zonenpos', 'welt', 'quelle_welt', 'gruppensuche', 'quelle_status')}
        eintrag['pos'] = pos
        eintrag['quelle'] = quelle
        if i.get('quelle_status'):
            eintrag['quelle'] = (quelle + ' · ' if quelle else '') + 'Termin: ' + i['quelle_status']
        if i.get('gruppensuche') and 'stufe' not in i:
            eintrag['stufe'] = gs_stufe(i['gruppensuche'])
            eintrag['quelle'] = (eintrag['quelle'] + ' · ' if eintrag['quelle'] else '') + 'Stufe: ' + q_gs
        elif e and 'stufe' not in i and e.get('stufe'):
            eintrag['stufe'] = [int(v) if v else None for v in e['stufe']]
        for t in eintrag.get('teile', []):
            if t.get('gruppensuche'):
                t['stufe'] = gs_stufe(t.pop('gruppensuche'))
        if e and 'zone' not in i:
            eintrag['zone'] = zonenname(e['karte'])
        elif i.get('zonenpos') and 'zone' not in i:
            eintrag['zone'] = zonenname(i['zonenpos'][0])
        # Bosse aus dem Client (DungeonEncounter) für Instanzen/Teile mit 'map'
        for t in [eintrag] + eintrag.get('teile', []):
            if t.get('map'):
                b = sorted((r for r in enc if r['MapID'] == str(t['map'])), key=lambda r: int(r['OrderIndex']))
                t['bosse'] = [r['Name_lang'] for r in b]
                del t['map']
                if not eintrag['quelle'] or 'DungeonEncounter' not in eintrag['quelle']:
                    eintrag['quelle'] = (eintrag['quelle'] + ' · ' if eintrag['quelle'] else '') + 'Bosse: ' + q_client + ' (DungeonEncounter)'
        O['instanzen'].append(eintrag)

    # --- Flugpunkte (Leatrix) + Routen (Client TaxiPath/TaxiPathNode) ---------------
    tn = rows('TaxiNodes')
    tn_name = {t['ID']: t['Name_lang'] for t in tn}   # Name wie am Flugmeister (Leatrix schreibt teils anders)
    knoten = {}
    for t in tn:
        if t['ContinentID'] in ('0', '1'):
            knoten[t['ID']] = welt_zu_az(t['ContinentID'], float(t['Pos_0']), float(t['Pos_1']))
    fp_ids = {}
    for e in LX['symbole']:
        if not e['typ'].startswith('Flight'):
            continue
        pos = zone_zu_az(e['karte'], e['x'], e['y'])
        if not pos:
            continue
        best = min(knoten.items(), key=lambda kv: math.dist(kv[1], pos))
        fr = {'FlightA': 'allianz', 'FlightH': 'horde', 'FlightN': 'neutral'}[e['typ']]
        tid = best[0] if math.dist(best[1], pos) < 2.5 else None
        O['flugpunkte'].append({'name': tn_name[tid] if tid else e['name'], 'fraktion': fr, 'pos': pos, 'taxi': int(tid) if tid else None})
        if tid:
            fp_ids.setdefault(tid, set()).add(fr)
    pfade = {}
    for p in rows('TaxiPathNode'):
        pfade.setdefault(p['PathID'], []).append(p)
    gesehen = set()
    for tp in rows('TaxiPath'):
        a, b = tp['FromTaxiNode'], tp['ToTaxiNode']
        if a not in fp_ids or b not in fp_ids:
            continue
        frs = fp_ids[a] | fp_ids[b]
        fr = 'neutral' if frs == {'neutral'} else ('allianz' if 'allianz' in frs and 'horde' not in frs else
                                                   'horde' if 'horde' in frs and 'allianz' not in frs else 'beide')
        schluessel = tuple(sorted((a, b)))
        if schluessel in gesehen:
            continue
        gesehen.add(schluessel)
        pts = sorted(pfade.get(tp['ID'], []), key=lambda p: int(p['NodeIndex']))
        linie = [welt_zu_az(p['ContinentID'], float(p['Loc_0']), float(p['Loc_1'])) for p in pts if p['ContinentID'] in ('0', '1')]
        linie = [linie[i] for i in range(0, len(linie), 3)] + linie[-1:]  # ausdünnen
        O['flugrouten'].append({'von': int(a), 'nach': int(b), 'fraktion': fr, 'linie': linie})

    # Ergänzte Flugpunkte (Beleg: ERG['flugpunkte_hinweis']) – nach den Routen, damit keine Linien entstehen
    for g in ERG.get('flugpunkte', []):
        tid = str(g['taxi'])
        O['flugpunkte'].append({'name': tn_name[tid], 'fraktion': g['fraktion'], 'pos': knoten[tid], 'taxi': g['taxi']})

    # --- Schiffe, Zeppeline, Bahn, Portale -----------------------------------------------
    art = lambda n: 'zeppelin' if n.startswith('Zeppelin') else 'bahn' if n.startswith('Bahn') else 'portal' if n.startswith('Portal') else 'boot'
    for e in LX['symbole']:
        if not (e['typ'].startswith('Travel') or e['typ'].startswith('Portal')):
            continue
        fr = {'A': 'allianz', 'H': 'horde', 'N': 'neutral'}[e['typ'][-1]]
        r = {'art': art(e['name']), 'name': e['name'], 'fraktion': fr, 'pos': zone_zu_az(e['karte'], e['x'], e['y']),
             'zone': zonenname(e['karte']), 'zone_id': e['karte'], 'zielzone': e.get('ziel')}
        umb = ERG.get('reisen_namen', {}).get(e['name_en'])   # belegte Korrektur (Begründung in reisen_namen_hinweis)
        if umb:
            r.update({'name': umb['name'], 'name_client': e['name'], 'art_text': umb['art_text'],
                      'quelle': f'Lage: {q_lx}. Name: Forever-Client (Transportkarten „Himmelsschneider von Dalaran/Mulgore“), Guides'})
        O['reisen'].append(r)
    # Verbindungslinien: Anleger A (Zone a -> b) mit Gegenstück B (Zone b -> a, gleiche Art) verbinden
    O['reiselinien'] = []
    paare = set()
    for i, r in enumerate(O['reisen']):
        if not r['zielzone']:
            continue
        kand = [(j, q) for j, q in enumerate(O['reisen']) if j != i and q['art'] == r['art']
                and q['zone_id'] == r['zielzone'] and q['zielzone'] == r['zone_id']]
        if not kand:  # Rundrouten (z. B. Southshore -> Auberdine -> Menethil): nächster Anleger gleicher Art in der Zielzone
            kand = [(j, q) for j, q in enumerate(O['reisen']) if j != i and q['art'] == r['art'] and q['zone_id'] == r['zielzone']]
        if kand:
            j, q = min(kand, key=lambda jq: math.dist(jq[1]['pos'], r['pos']))
            key = tuple(sorted((i, j)))
            if key not in paare:
                paare.add(key)
                O['reiselinien'].append({'art': r['art'], 'fraktion': r['fraktion'] if r['fraktion'] == q['fraktion'] else 'neutral',
                                         'linie': [r['pos'], q['pos']], 'name': r['name']})
        elif r['art'] == 'portal':
            ziel = next((h['pos'] for h in O['hauptstaedte'] if h['id'] == r['zielzone']), None)
            if ziel:
                O['reiselinien'].append({'art': 'portal', 'fraktion': r['fraktion'], 'linie': [r['pos'], ziel], 'name': r['name']})
        else:
            print('ohne Gegenstück:', r['name'], r['zone'])
    setze_fahrwege(O['reiselinien'])
    weiche_inseln(O['reiselinien'])
    weiche_mahlstrom(O['reiselinien'])
    weiche_titel(O['reiselinien'])
    O['quellen']['fahrwege'] = f'Fahrwege der Schiffe und Zeppeline: Spielclient WoW Forever {BUILD} (Weg im Spiel, über das Meer die Route des Ladebildschirms)'

    # --- Geistheiler -------------------------------------------------------------------
    for e in LX['symbole']:
        if e['typ'] == 'Spirit':
            O['geistheiler'].append({'pos': zone_zu_az(e['karte'], e['x'], e['y']), 'zone': zonenname(e['karte'])})
    for g in ERG.get('geistheiler', []):  # neue Zonen: Leatrix kennt sie nicht, Lage laut Wowhead Forever
        uid, x, y = g['zonenpos']
        O['geistheiler'].append({'pos': zone_zu_az(uid, x, y), 'zone': zonenname(uid), 'quelle': 'Wowhead Forever (NPC 6491), Stand 09.12.2026'})

    # --- Gasthäuser (daten/ergaenzungen.json: Add-on NaowhForever + Wowhead Forever) ------
    O['gasthaeuser'] = []
    for g in ERG.get('gasthaeuser', []):
        if g.get('nicht_auf_karte'):  # geprüft: kein Gasthaus der offenen Welt (Begründung steht im Eintrag)
            continue
        uid, x, y = g['zonenpos']
        pos = zone_zu_az(uid, x, y)
        if not pos:
            raise SystemExit('Gasthaus ohne Kartenfläche: ' + g['name'])
        stadt = next((h for h in O['hauptstaedte'] if h['id'] == uid), None)
        if stadt:
            ort = stadt['name']
        else:  # nächster Ort (AreaPOI) im Umkreis von 4 Kartenpixeln, sonst ohne Ort
            nah = min(O['siedlungen'], key=lambda s: math.dist(s['pos'], pos))
            ort = nah['name'] if math.dist(nah['pos'], pos) < 4 else None
        eintrag = {k: v for k, v in g.items() if k != 'zonenpos'}
        eintrag.update({'pos': pos, 'zone': zonenname(uid), 'zone_id': uid, 'ort': g.get('ort') or ort})  # ort: Teilgebiet laut Gelände
        O['gasthaeuser'].append(eintrag)

    O = deutsch(O)
    # Seewege (werkzeuge/seewege.py): nur noch Rückfall für Schiffslinien ohne Fahrweg im Client
    for l in O['reiselinien']:
        if l.get('verlauf'):
            continue
        a = l['linie'][0]
        weg = ERG.get('seewege', {}).get(f"{l.get('name_client', l['name'])}@{round(a[0])},{round(a[1])}")
        if weg:
            l['linie'] = weg
    # Kartennamen (karten.js) ebenfalls eindeutschen
    kp = os.path.join(PROJ, 'docs', 'daten', 'karten.js')
    kt = open(kp, encoding='utf-8').read()
    kj = json.loads(kt[kt.index('{'):kt.rindex('}') + 1])
    for e in kj['zonen'] + kj['staedte'] + kj['kontinente']:   # Namen jedes Mal frisch aus dem Client, dann eindeutschen
        e['name'] = uimaps[str(e['id'])]['Name_lang']
        e.pop('name_client', None), e.pop('name_alt', None)
    open(kp, 'w', encoding='utf-8').write(kt[:kt.index('{')] + json.dumps(deutsch(kj), ensure_ascii=False) + kt[kt.rindex('}') + 1:])
    with open(os.path.join(PROJ, 'docs', 'daten', 'orte.js'), 'w', encoding='utf-8') as fh:
        fh.write('// automatisch erzeugt von werkzeuge/baue_daten.py – Ergänzungen in daten/ergaenzungen.json\n')
        fh.write('window.ORTE = ' + json.dumps(O, ensure_ascii=False) + ';\n')
    print({k: len(v) for k, v in O.items() if isinstance(v, list)})


if __name__ == '__main__':
    main()
