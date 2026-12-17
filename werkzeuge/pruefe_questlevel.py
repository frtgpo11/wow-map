"""Zonenstufen aus den Questleveln des Add-ons NaowhForever_DiscoveryData (Quests.lua).

Regel (17.12.2026): je Zone alle Quests der Zone (Karte = UiMap-ID der Zone) ohne Instanz-, Schlachtfeld-, wiederholbare
und Klassenquests. Quests, deren Questlevel oder Mindeststufe mehr als 12 vom Median abweicht, fallen als Ausreißer weg
(Ereignis- und Argent-Dawn-Quests der Stufe 60 in Anfangszonen). Spanne = niedrigste Mindeststufe der übrigen Quests
(ab wann man dort questen kann) bis 90. Perzentil des Questlevels.

    python werkzeuge/pruefe_questlevel.py            # Tabelle
    python werkzeuge/pruefe_questlevel.py --schreibe # daten/zonen_questlevel.json neu schreiben
Quelle liegt als Kopie in recherche/quellen/addon/ (Quests.lua + .toc aus dem AddOns-Ordner des Spiels)."""
import re, json, collections, sys, os
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join(PROJ, 'recherche', 'quellen', 'addon', 'Quests.lua')

def lade(pfad=QUELLE):
    s = open(pfad, encoding='utf-8').read()
    def block(name):
        return re.search(r'^D\.' + name + r' = \{\n(.*?)^\}', s, re.S | re.M).group(1)
    Q = {}
    for m in re.finditer(r'^\s*\[(\d+)\] = \{ "((?:[^"\\]|\\.)*)", (\d+), (\d+), (\d+), (\d+), (\d+), (\d+),', block('Quests'), re.M):
        i, n, lv, rl, side, races, cls, mp = m.groups()
        Q[int(i)] = dict(n=n, lv=int(lv), rl=int(rl), cls=int(cls), map=int(mp))
    aus = set()
    for k in ('Dungeon', 'Battleground', 'Repeatable'):
        aus |= set(int(x) for x in re.findall(r'\[(\d+)\] = true', block(k)))
    z = collections.defaultdict(list)
    for i, q in Q.items():
        if i in aus or q['cls'] or q['lv'] <= 0: continue
        z[q['map']].append((q['lv'], q['rl']))
    return z

def pct(a, p):
    a = sorted(a); k = (len(a) - 1) * p; f = int(k); c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)

AUSREISSER = 12

def spanne(P):
    """P = [(Questlevel, Mindeststufe)]. Von: niedrigste Mindeststufe (ab wann man dort Quests annehmen kann),
    bis: 90. Perzentil des Questlevels. Ausreißer je Wert (mehr als 12 Stufen vom Median) entfallen zuvor."""
    ml = pct([a for a, b in P], .5); mr = pct([b for a, b in P], .5)
    K = [(a, b) for a, b in P if abs(a - ml) <= AUSREISSER and abs(b - mr) <= AUSREISSER]
    lv = [a for a, b in K]; rl = [b for a, b in K]
    return [max(1, min(rl)), max(round(pct(lv, .9)), min(rl))], len(K), len(P)

if __name__ == '__main__':
    z = lade()
    s2 = open(os.path.join(PROJ, 'docs', 'daten', 'orte.js'), encoding='utf-8').read(); O = json.loads(s2[s2.index('{'):s2.rindex('}') + 1])
    erg = {}
    for zz in O['zonen']:
        L = z.get(zz['id'], [])
        if not L: print(f"{zz['name']:28} keine Quests"); continue
        sp, k, n = spanne(L); erg[str(zz['id'])] = {'stufe': sp, 'quests': k, 'ausreisser': n - k}
        print(f"{zz['name']:28} {sp[0]}-{sp[1]}  ({k} Quests, {n - k} Ausreißer)")
    if '--schreibe' in sys.argv:
        toc = open(os.path.join(os.path.dirname(QUELLE), 'NaowhForever_DiscoveryData.toc'), encoding='utf-8').read()
        ver = re.search(r'## Version: (\S+)', toc).group(1)
        out = {'_quelle': f'Add-on NaowhForever_DiscoveryData {ver} (Quests.lua, Stand 15.12.2026): Mindeststufe und Questlevel je Zone',
               '_regel': 'Quests der Zone ohne Instanz-, Schlachtfeld-, wiederholbare und Klassenquests; Ausreißer (mehr als 12 Stufen vom Median) entfernt; von der niedrigsten Mindeststufe der Quests bis zum 90. Perzentil des Questlevels',
               '_ohne_angabe': {str(zz['id']): 'Keine Quests im Add-on-Datenbestand' for zz in O['zonen'] if str(zz['id']) not in erg},
               'zonen': erg}
        json.dump(out, open(os.path.join(PROJ, 'daten', 'zonen_questlevel.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('geschrieben:', len(erg), 'Zonen')
