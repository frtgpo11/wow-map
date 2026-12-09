"""Test des Mess-Add-ons ohne Spiel.

1. Lädt WoWMapMessung.lua in Lua 5.1 (Paket lupa) mit nachgebauter Spiel-API, spielt Gastwirt, Händler, Flugmeister,
   Tod/Freilassen/Geistheiler, Wiederbelebung, Instanz-Eingang, Beschwörung, Schlachtfeld, Befehle und Fehlerfälle durch
   und schreibt die SavedVariables im Format des Spiels. Lagen = echte Kartenpunkte aus docs/daten/orte.js.
2. Schreibt eine zweite Messdatei mit Grenzfällen (Abweichung, fehlende Punkte, bekannte Ausnahme, nicht umrechenbar).
3. Lässt pruefe_lage.py beide Dateien auswerten (Bericht in einen Temp-Ordner, der echte Bericht bleibt unberührt)
   und prüft die Ergebnisse.

Aufruf:  python werkzeuge/addon/teste_wowmapmessung.py      (braucht: pip install lupa; pruefe_lage.py läuft mit „python“)
"""
import json, math, os, re, shutil, subprocess, sys, tempfile

try:
    import lupa.lua51 as lupa
except ImportError:
    sys.exit('Paket lupa fehlt: pip install lupa')

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HIER, '..', '..'))
ADDON = os.path.join(HIER, 'WoWMapMessung', 'WoWMapMessung.lua')
TMP = os.path.join(tempfile.gettempdir(), 'wowmapmessung_test')


def lade_js(pfad):
    s = open(pfad, encoding='utf-8').read()
    return json.loads(s[s.index('=') + 1:s.rindex(';')])


O = lade_js(os.path.join(PROJ, 'docs', 'daten', 'orte.js'))
K = lade_js(os.path.join(PROJ, 'docs', 'daten', 'karten.js'))
RECT = {e['id']: e['rect'] for e in K['zonen'] + K['staedte'] + K['kontinente']}


def zone_von(pos):
    """Kleinste Zone/Stadt, deren Rechteck den Kartenpunkt enthält."""
    best = None
    for e in K['zonen'] + K['staedte']:
        r = e['rect']
        if r[0] <= pos[0] <= r[0] + r[2] and r[1] <= pos[1] <= r[1] + r[3] and (best is None or r[2] * r[3] < best[1]):
            best = (e['id'], r[2] * r[3])
    return best[0]


def zp(pos, dx_m=0.0, dy_m=0.0, uimap=None):
    """Azeroth-Pixel (+ Versatz in Metern) → (UiMap, x, y 0–1); Umkehrung von zone_zu_az."""
    uimap = uimap or zone_von(pos)
    r = RECT[uimap]
    return uimap, (pos[0] + dx_m / 44.7 - r[0]) / r[2], (pos[1] + dy_m / 44.7 - r[1]) / r[3]


def lua_text(v):
    """Python- oder Lua-Wert → Text wie in den SavedVariables des Spiels."""
    if lupa.lua_type(v) == 'table':
        v = dict(v.items())
        if v and sorted(v) == list(range(1, len(v) + 1)):
            v = [v[k] for k in range(1, len(v) + 1)]
    if isinstance(v, dict):
        return '{\n' + ''.join(f'[{json.dumps(k) if isinstance(k, str) else k}] = {lua_text(w)},\n' for k, w in v.items()) + '}'
    if isinstance(v, list):
        return '{\n' + ''.join(f'{lua_text(w)}, -- [{i}]\n' for i, w in enumerate(v, 1)) + '}'
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, str):
        return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return repr(v)


def schreibe_sv(ordner, db):
    os.makedirs(os.path.join(TMP, ordner), exist_ok=True)
    pfad = os.path.join(TMP, ordner, 'WoWMapMessung.lua')
    open(pfad, 'w', encoding='utf-8', newline='\n').write('\nWoWMapMessungDB = ' + lua_text(db) + '\n')
    return pfad


# --- 1. Add-on in Lua 5.1 mit nachgebauter Spiel-API -------------------------------------------
lua = lupa.LuaRuntime(unpack_returned_tuples=True)
lua.execute(r'''
W = { zeit = 1000, karte = 1453, x = 0.5, y = 0.5, drin = false, typ = "none", geist = false, tot = false,
      tempo = 0, optionen = {}, taxi = {}, timer = {}, chat = {}, events = {}, unbekannt = {},
      instanz = { "Hyjalgipfel", "raid", 9, "40 Spieler", 40, 0, false, 2981, 40 } }
function GetTime() return W.zeit end
function GetServerTime() return 1796800000 + math.floor(W.zeit) end
function GetBuildInfo() return "1.60.1", "71346", "Dec 1 2026", 16001, "", "" end
function IsInInstance() return W.drin, W.typ end
function GetInstanceInfo() return unpack(W.instanz) end
function UnitIsGhost(u) return W.geist end
function UnitIsDeadOrGhost(u) return W.tot or W.geist end
function GetUnitSpeed(u) return W.tempo end
function UnitGUID(u) if u == "npc" then return W.guid end end
function UnitName(u) if u == "npc" then return W.npcname end end
function GetSubZoneText() return W.subzone or "" end
function GetZoneText() return "Zone" end
function CreateVector2D(x, y) return { x = x, y = y } end
function issecretvalue(v) return false end
function GetTaxiMapID() return 1414 end
C_Map = {
  GetBestMapForUnit = function(u) if W.drin then return 9999 end return W.karte end,
  GetPlayerMapPosition = function(k, u) if W.drin then return nil end return { GetXY = function() return W.x, W.y end } end,
  GetWorldPosFromMapPos = function(k, v) return 0, { x = -9000 + v.x, y = 500 + v.y } end,
  GetMapInfo = function(k) return { name = "Karte" .. k } end,
}
C_GossipInfo = { GetOptions = function() return W.optionen end }
C_TaxiMap = { GetAllTaxiNodes = function(k) return W.taxi end }
C_Timer = { After = function(s, f) table.insert(W.timer, f) end }
Enum = { PlayerInteractionType = { Gossip = 3, SpiritHealer = 18, Binder = 20 },
         FlightPathState = { Current = 0, Reachable = 1, Unreachable = 2 } }
DEFAULT_CHAT_FRAME = { AddMessage = function(self, t) table.insert(W.chat, t) end }
SlashCmdList = {}
local rahmen = {}
function CreateFrame(art)
  local f = { skripte = {} }
  function f:RegisterEvent(e)
    if W.unbekannt[e] then error("Attempt to register unknown event \"" .. e .. "\"") end
    W.events[e] = true
  end
  function f:SetScript(n, fn) self.skripte[n] = fn end
  table.insert(rahmen, f)
  return f
end
function feuer(e, ...) for _, f in ipairs(rahmen) do if f.skripte.OnEvent and W.events[e] then f.skripte.OnEvent(f, e, ...) end end end
function ticks(n) for i = 1, n do W.zeit = W.zeit + 0.2; for _, f in ipairs(rahmen) do if f.skripte.OnUpdate then f.skripte.OnUpdate(f, 0.2) end end end end
function timer() local t = W.timer; W.timer = {}; for _, f in ipairs(t) do f() end end
function slash(t) SlashCmdList["WOWMAPMESSUNG"](t) end
''')
W, G = lua.globals().W, lua.globals()
tab = lua.table_from


def lade_addon():
    code = open(ADDON, encoding='utf-8').read()
    lua.eval('function(code) return assert(loadstring(code, "@WoWMapMessung.lua")) end')(code)('WoWMapMessung', lua.table())


def setze(pos, dx=0.0, dy=0.0):
    W.karte, W.x, W.y = zp(pos, dx, dy)


def messungen():
    db = G.WoWMapMessungDB
    return [dict(m.items()) for m in db.messungen.values()] if db else []


def npc(nr, name, *symbole):
    W.guid, W.npcname = f'Creature-0-5250-0-17-{nr}-0000ABCDEF', name
    W.optionen = tab([tab({'icon': s, 'name': 'Option'}) for s in symbole])


lade_addon()
G.feuer('ADDON_LOADED', 'Anderes')
assert G.WoWMapMessungDB is None
G.feuer('ADDON_LOADED', 'WoWMapMessung')
assert G.WoWMapMessungDB.version == 1
G.feuer('PLAYER_ENTERING_WORLD', True, False)
G.ticks(5)

# Gastwirtin Allison (Sturmwind), 8 m neben dem Kartenpunkt; zwei Ereignisse je Gespräch zählen einmal
allison = next(g for g in O['gasthaeuser'] if g['name'] == 'Gastwirtin Allison')
setze(allison['pos'], 8, 0)
npc(allison['npc'], allison['name'], 132053, 132052)
n_chat = len(W.chat)
G.feuer('GOSSIP_SHOW'); G.feuer('PLAYER_INTERACTION_MANAGER_FRAME_SHOW', 3)
assert len(messungen()) == 1 and 'Gastwirtin Allison' in list(W.chat.values())[n_chat], list(W.chat.values())[n_chat:]
G.ticks(60); G.feuer('GOSSIP_SHOW')
ms = messungen()
assert len(ms) == 1 and ms[0]['anzahl'] == 2 and ms[0]['npc'] == allison['npc'], ms

# Händler ohne Gasthaus-Option: keine Messung
npc(1257, 'Händler', 132060); G.ticks(60); G.feuer('GOSSIP_SHOW')
assert len(messungen()) == 1

# Gastwirt, den die Karte nicht kennt (erfundene NPC-ID, Westfall), Option mit dem anderen Gasthaus-Symbol
W.karte, W.x, W.y = 1436, 0.30, 0.20
npc(999999, 'Gastwirt Unbekannt', 136458); G.ticks(60); G.feuer('GOSSIP_SHOW')
assert len(messungen()) == 2

# Flugmeister: eigener Flugpunkt (Zustand Current) mit TaxiNodes-ID, 6 m daneben
fp = O['flugpunkte'][0]
setze(fp['pos'], 0, 6)
npc(2835, 'Flugmeister')
W.taxi = tab([tab({'nodeID': 999, 'name': 'Woanders', 'state': 1}), tab({'nodeID': fp['taxi'], 'name': fp['name'], 'state': 0})])
G.ticks(60); G.feuer('TAXIMAP_OPENED')
m = messungen()[-1]
assert m['art'] == 'flugmeister' and m['knoten'] == fp['taxi'] and m['knotenname'] == fp['name'], m

# Tod weit weg, Freilassen, Spiel versetzt erst nach 0,8 s; Ankunft 15 m neben dem Geistheiler, dann Gespräch
gh = O['geistheiler'][5]
setze(gh['pos'], 400, 300)
W.tot = True; G.feuer('PLAYER_DEAD'); G.ticks(3)
W.tot, W.geist = False, True; G.feuer('PLAYER_ALIVE'); G.ticks(4)
assert messungen()[-1]['art'] == 'flugmeister'
setze(gh['pos'], 15, 0); G.ticks(1)
assert messungen()[-1]['art'] == 'friedhof', messungen()[-1]
npc(6491, 'Geistheiler', 132054)
setze(gh['pos'], 4, 0); G.ticks(2)
G.feuer('GOSSIP_SHOW'); G.feuer('CONFIRM_XP_LOSS'); G.feuer('PLAYER_INTERACTION_MANAGER_FRAME_SHOW', 18)
ms = messungen()
assert ms[-1]['art'] == 'geistheiler' and ms[-1]['npc'] == 6491 and sum(x['art'] == 'geistheiler' for x in ms) == 1, ms
W.geist = False

# Wiederbelebung vor dem Freilassen: keine Friedhofsmessung
W.tot = True; G.feuer('PLAYER_DEAD'); G.ticks(2); W.tot = False; G.feuer('PLAYER_ALIVE')
setze(gh['pos'], 200, 0); G.ticks(30)
assert sum(x['art'] == 'friedhof' for x in messungen()) == 1

# Instanz-Eingang Hyjalgipfel: hineinlaufen, 20 m neben dem Kartenpunkt
hy = next(i for i in O['instanzen'] if i['name'] == 'Hyjalgipfel')
W.tempo, W.subzone = 7.0, 'Nordrend'
setze(hy['pos'], 0, 20); G.ticks(3)
G.feuer('PLAYER_LEAVING_WORLD'); G.feuer('LOADING_SCREEN_ENABLED')
W.drin, W.typ, W.subzone = True, 'raid', 'Innen'
G.ticks(5); G.feuer('PLAYER_ENTERING_WORLD', False, False); G.timer()
m = messungen()[-1]
assert (m['art'], m['instanz'], m['name'], m['tempo'], m.get('teleport'), m['gebiet']) == ('instanz', 2981, 'Hyjalgipfel', 7.0, None, 'Nordrend'), m

# Instanz verlassen und /reload: keine Messung
G.feuer('PLAYER_LEAVING_WORLD'); W.drin, W.typ = False, 'none'; G.feuer('PLAYER_ENTERING_WORLD', False, False); G.timer()
G.feuer('PLAYER_ENTERING_WORLD', False, True); G.timer()
assert sum(x['art'] == 'instanz' for x in messungen()) == 1

# Beschwörung in die Todesminen: als Teleport markiert
W.instanz = tab(['Die Todesminen', 'party', 1, 'Normal', 5, 0, False, 36, 5])
W.tempo, W.subzone = 0.0, 'Mondbruch'
W.karte, W.x, W.y = 1436, 0.60, 0.40; G.ticks(3)
G.feuer('CONFIRM_SUMMON', 0, False); G.ticks(10)
G.feuer('LOADING_SCREEN_ENABLED'); W.drin, W.typ = True, 'party'; G.feuer('PLAYER_ENTERING_WORLD', False, False); G.timer()
m = messungen()[-1]
assert m['instanz'] == 36 and m['teleport'] is True, m
W.drin, W.typ = False, 'none'

# Schlachtfeld: keine Messung
W.instanz = tab(['Warsongschlucht', 'pvp', 0, '', 10, 0, False, 489, 10]); W.tempo = 7.0
G.ticks(3); G.feuer('LOADING_SCREEN_ENABLED'); W.drin, W.typ = True, 'pvp'; G.feuer('PLAYER_ENTERING_WORLD', False, False); G.timer()
assert messungen()[-1]['instanz'] == 36
W.drin, W.typ = False, 'none'

# Befehle
n_chat = len(W.chat)
G.slash(''); G.slash('hier'); G.slash('stumm'); G.slash('stumm')
befehle = list(W.chat.values())[n_chat:]
assert '7 Messungen' in befehle[0] and 'Meldungen aus.' in befehle[-2] and 'Meldungen an.' in befehle[-1], befehle

# Fehler werden abgefangen, einmal gemeldet und gespeichert
alt = G.C_Map.GetBestMapForUnit
G.C_Map.GetBestMapForUnit = lua.eval('function() error("Testfehler") end')
G.ticks(2)
assert 'Testfehler' in G.WoWMapMessungDB.fehler.text
G.C_Map.GetBestMapForUnit = alt
G.WoWMapMessungDB.fehler = None

sv1 = schreibe_sv('konto1', G.WoWMapMessungDB)

# Ereignis, das das Spiel nicht kennt: Add-on lädt trotzdem und meldet es
W.unbekannt = tab({'CONFIRM_SUMMON': True})
G.WoWMapMessungDB = None
n_chat = len(W.chat)
lade_addon(); G.feuer('ADDON_LOADED', 'WoWMapMessung')
assert any('CONFIRM_SUMMON' in t for t in list(W.chat.values())[n_chat:])
print('Add-on: alle Prüfungen bestanden')

# --- 2. Grenzfälle für die Auswertung ---------------------------------------------------------
gast = {g['name']: g for g in O['gasthaeuser']}
sebelia = next(g for g in O['gasthaeuser'] if g['name'].endswith('Sebelia'))
inst = {i['name']: i for i in O['instanzen']}
wh = json.load(open(os.path.join(PROJ, 'daten', 'roh', 'wowhead', 'geistheiler_6491.json'), encoding='utf-8'))
fehlend = next((uid, x / 100, y / 100) for uid, x, y in wh['punkte'] if uid in RECT
               and min(math.dist([RECT[uid][0] + x / 100 * RECT[uid][2], RECT[uid][1] + y / 100 * RECT[uid][3]], g['pos'])
                       for g in O['geistheiler']) * 44.7 > 300)


def eintrag(art, pos, dx=0.0, dy=0.0, **felder):
    k, x, y = zp(pos, dx, dy)
    return {'art': art, 'karte': k, 'x': x, 'y': y, 'zeit': 1796900000, 'build': '1.60.1.71346', 'anzahl': 1, **felder}


sv2 = schreibe_sv('konto2', {'version': 1, 'fehler': {'text': 'Testfehler aus dem Spiel', 'zeit': 1}, 'messungen': [
    eintrag('gastwirt', gast['Gastwirt Firebrew']['pos'], 150, 0, npc=gast['Gastwirt Firebrew']['npc'], name='Gastwirt Firebrew'),
    eintrag('gastwirt', sebelia['pos'], 5, 0, npc=sebelia['npc'], name=sebelia['name']),
    {'art': 'geistheiler', 'karte': fehlend[0], 'x': fehlend[1], 'y': fehlend[2], 'npc': 6491, 'name': 'Geistheiler', 'zeit': 1796900100, 'anzahl': 3},
    eintrag('instanz', inst['Der Blackrock']['pos'], 300, 0, instanz=230, name='Blackrocktiefen', typ='party', tempo=7, alter=0),
    eintrag('instanz', inst['Der Blackrock']['pos'], 0, 500, instanz=409, name='Geschmolzener Kern', typ='raid', tempo=7, alter=0),
    {'art': 'friedhof', 'karte': 999999, 'x': 0.5, 'y': 0.5, 'zeit': 1796900200, 'anzahl': 1},
    eintrag('flugmeister', O['flugpunkte'][3]['pos'], 3, 0, knoten=99999, knotenname='Neuer Flugpunkt "Test" \\ X', npc=1),
]})

# --- 3. Auswertung mit pruefe_lage.py ---------------------------------------------------------
bericht = os.path.join(TMP, 'bericht.md')
python = shutil.which('python') or sys.executable
lauf = subprocess.run([python, '-X', 'utf8', os.path.join(PROJ, 'werkzeuge', 'pruefe_lage.py'), '--messung',
                       os.path.join(TMP, 'konto*', 'WoWMapMessung.lua'), '--bericht', bericht], capture_output=True, text=True, encoding='utf-8')
assert lauf.returncode == 0, lauf.stderr
b = open(bericht, encoding='utf-8').read()


def zeile_mit(*teile):
    z = [l for l in b.splitlines() if all(t in l for t in teile)]
    assert z, f'keine Berichtszeile mit {teile}'
    return z[0]


assert re.search(r'\| Im Spiel gemessen \| Add-on WoWMapMessung \(14 Messungen, zuletzt [\d.]+\) \| 12 \| 6 \|', b), zeile_mit('Im Spiel gemessen')
assert 'stimmt' in zeile_mit('Gastwirtin Allison, ', 'Gasthaus Gastwirtin Allison (Sturmwind)', '| 8 m |')
assert '**neu – prüfen**' in zeile_mit('| Gastwirt | Gastwirt Firebrew, ', '| 150 m |')
assert 'stimmt' in zeile_mit('| Flugmeister |', 'Flugpunkt ' + O['flugpunkte'][0]['name'], '| 6 m |')
assert 'stimmt' in zeile_mit('Friedhof (Ankunft als Geist)', f'Geistheiler {gh["zone"]}', '| 15 m |')
assert 'stimmt' in zeile_mit('| Geistheiler |', f'Geistheiler {gh["zone"]}', '| 4 m |')
assert 'stimmt' in zeile_mit('Eingang Hyjalgipfel', '| 20 m |')
assert 'bekannt: Ein Symbol' in zeile_mit('Eingang Der Blackrock (Blackrocktiefen)', '| 300 m |')
assert 'nicht ausgewertet' in zeile_mit('Die Todesminen')
assert 'nicht umrechenbar' in zeile_mit('Karte 999999')
for t in ('- Add-on meldet einen Fehler: Testfehler aus dem Spiel',
          '- Gasthaus Gastwirt Firebrew (Ironforge): im Spiel 150 m daneben gemessen',
          '- Geistheiler im Spiel gemessen, fehlt auf der Karte',
          '- Instanz-Eingang im Spiel gemessen, fehlt auf der Karte: Geschmolzener Kern',
          '- Flugmeister im Spiel gemessen, fehlt auf der Karte: Neuer Flugpunkt "Test" \\ X',
          '- Gastwirt im Spiel gemessen, fehlt auf der Karte: Gastwirt Unbekannt',
          '- Hyjalgipfel: Eingang im Spiel bestätigt (20 m)',
          '- Im Spiel bestätigt (erledigt): Gasthaus Sebelia (Hyjal), Eingang Hyjalgipfel',
          '- Lage ungefähr markiert: keine', '**gemessen (0 m) – fehlt auf der Karte**'):
    assert t in b, t
assert 'Sebelia (Hyjal)' not in zeile_mit('Gasthäuser, die nur eine Quelle kennt')
print('Auswertung: alle Prüfungen bestanden; Testdateien und Bericht in', TMP)
