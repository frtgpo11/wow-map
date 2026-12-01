# Datenprüfung gegen Forever-Quellen – 01.12.2026

Status: umgesetzt am 01.12.2026 (Raids, Dungeonstufen). Anlass: Recherche einer anderen KI (vom Nutzer eingefügt) plus zwei Referenzkarten.
Quellen:
- Blizzard: „World of Warcraft: Forever Raid Overview“ (news.blizzard.com/en-us/article/24303009), abgerufen 01.12.2026 [OFFIZIELL]
- Forever-Client 1.60.1.71139, Tabelle GroupFinderActivity (wago.tools, deDE), abgerufen 01.12.2026 → `daten/roh/db2/GroupFinderActivity.csv` [DATAMINING]
- Forever-Client 1.60.1.71139, TaxiNodes (bereits im Projekt) [DATAMINING]
- The Forever Era, interaktive Karte (theforeverera.com/en/map), Build 1.60.1.71091, Stand 18.11.2026 [COMMUNITY, aus Client-Daten]
- Forever Mastery, World Map (forevermastery.com/en/tools/world-map), Build 1.60.1.70888, Stand 01.11.2026 [COMMUNITY, aus Client-Daten]
- Leatrix Maps 1.60.35 (unsere bisherige Quelle für Zonen- und Dungeonstufen) [DATAMINING, Add-on]

## Behauptungen der anderen KI

| Behauptung | Befund | Sicherheit |
|---|---|---|
| Flusslande (Riverglades) fehlen | **Falsch.** Auf der Karte als „Flusslande“, NEU, Stufe 35–45. | hoch |
| Shen'dralas fehlt | **Falsch.** Auf der Karte, NEU, Stufe 35–45. | hoch |
| Hyjal, Zephras vorhanden | Richtig. | hoch |
| 44 Gebiete | Unsere Karte hat genau 44 (wie beide Referenzkarten). | hoch |
| 75 Flugmeister, 6 Schiffsrouten | Zahl stimmt für die Client-Tabelle; davon sind 9 keine normalen Flugmeister (s. u.). | hoch |
| Stufen „klassisch, nicht Forever“ | Teilweise berechtigt, siehe Dungeonstufen. | mittel |

## Echte Abweichungen

### 1. Raids (wichtigster Fehler)
Blizzard (offiziell): Am 09.12.2026 öffnen genau drei Raids: **Tiefengrabhügel** (10, Berg Hyjal, Eingänge über Hyjal, Winterquell und Schwarzschlundfeste), **Hyjalgipfel** (20) und **Onyxias Hort** (40, Zugang mit Drachenfeueramulett).
Unsere Karte zeigt zusätzlich: **Zul'Gurub**, **Geschmolzener Kern** und **Pechschwingenhort** (als Teil von „Der Blackrock“), **Ahn'Qiraj** („noch nicht verfügbar“). Diese stehen nicht auf Blizzards Plan (Raids nur im Client vorhanden, wie auch Naxxramas). Onyxias Hort hat bei uns keinen Hinweis „ab 09.12.2026“.
Tiefengrabhügel: Unser Hinweis „dritter Eingang unbekannt“ ist überholt, Blizzard nennt Winterquell.

### 2. Dungeonstufen (Client-Gruppensuche = Anzeige im Spiel)
| Dungeon | unsere Karte | Client GroupFinder | Forever Era |
|---|---|---|---|
| Das Verlies | 22–30 | 24–32 | 24–32 |
| Kral von Razorfen | fehlt | 29–38 | 29–38 |
| Hügel von Razorfen | fehlt | 37–46 | 37–46 |
| Höhlen des Wehklagens | 17–? | 15–24 | 17–24 |
| Stratholme | 58–? | 58–60 | 58–60 |
| Burg Schattenfang | 22–30 | 20–30 | 22–30 |
| Ausgrabungsstätte: Sumpfland | 24–29 | 26–33 | 24–29 |
| Ruinen von Lordaeron | 15–20 | 15–22 | 15–20 |
| Dalaran | 28–33 | 28–35 | 28–33 |
| Halle der Thanen | 13–18 | 13–20 | 13–18 |
| Die Versunkene Stadt | 35–40 | 35–42 | 35–40 |
| Feste Krol'dok | 40–45 | 40–47 | 40–45 |
| Gefängnis von Alcaz | 48–53 | 48–55 | 48–53 |
| Düsterbruch (Ost) | 56–60 | 54–60 | – |
| Scharlachrotes Kloster | 34–45 | Flügel 30–46 | 34–45 |
Übrige Dungeons stimmen überein.

### 3. Zonenstufen
Unsere Stufen (Leatrix) stimmen mit Forever Era überein. Die Client-Gruppensuche hat bewusst breite Spannen (z. B. Brachland 8–30) und ist als Zonenstufe ungeeignet. Abweichend: Flusslande 35–45 (Blizzard: „Mitte 30 bis Mitte 40“, passt), Shen'dralas 35–45 (nur Leatrix; Blizzard und Client nennen keine Stufe, Beta-Quests ab 35), Hyjal 60 (Client 55–60).

### 4. Flugpunkte (65 bei uns, 75 im Client)
Fehlend, aber kein Fehler: Dun Baldar und Frostwolf (Schlachtfeld Alteractal), zwei Nachthafen-Knoten (Druiden-Flüge), vier Türme der Östlichen Pestländer (Ereignis-Knoten).
Offen: **Hafen von Powderfuse** (Flusslande, Knoten 3274/3275). Client-Flags zeigen ihn auf keiner Fraktionskarte; Guides nennen einen neutralen Flugmeister mit unklarem Ziel. Sicherheit niedrig, nicht ergänzt.

### 5. Schiffe
Forever Era: 6 Schiffsrouten (neu: Sturmwind–Auberdine, Menethil–Southshore, Steamwheedle-Hafen–Hafen von Powderfuse). Alle sind bei uns enthalten (dazu die Boote nach Rut'theran und Feathermoon sowie die Zephras-Verbindungen).

## Zweite Prüfrunde (01.12.2026, Zusammenfassung mehrerer KI-Chats)

| Punkt | Befund | Umsetzung |
|---|---|---|
| Shen'dralas 35–45 nicht belegt | Richtig. Weder Blizzard noch Gruppensuche nennen eine Stufe. Gegner im Spiel laut Bind on Forever (bindonforever.com/npcs/shendralas, abgerufen 01.12.2026): meist 41–43, Elite 45, einzelne 37–38; die Seite selbst nennt 38–43. | 38–45, in der Infotafel als Schätzung mit Quelle gekennzeichnet |
| Hyjal 60 → 55–60 | Client-Gruppensuche: 55–60 (eigene Prüfung GroupFinderActivity). | 55–60 mit Hinweis |
| Flusslande 35–45 | Blizzard: „roughly levels 35 to 45“. | bleibt, Hinweis ergänzt |
| Zeppeline Orgrimmar–Unterstadt und Orgrimmar–Grom'gol fehlen | Falsch: vorhanden, nur in der Allianz-Ansicht ausgeblendet. | – |
| Himmelsschiff Zephras–Mulgore fehlt | Falsch: vorhanden (Horde), nur in der Allianz-Ansicht ausgeblendet. | – |
| Linie Southshore–Auberdine über die Insel Zephras | Richtig. Dazu liefen auch Sturmwind–Auberdine, Auberdine–Menethil (über Nord-Kalimdor) und Tanaris–Flusslande (über die Brennende Steppe) als Bogen über Land. | Seewege über das Meer (werkzeuge/seewege.py, Wegsuche auf der Wassermaske) |
| Theramore–Southshore Einbahnstraße? | Unsere Daten (Leatrix) zeigen Menethil–Theramore und den Rundkurs Auberdine–Menethil–Southshore, wie Blizzard und Method. | bleibt |
| Steinkrallengebirge 15–27, Gebirgspass 55–60 | Leatrix-Werte, kein Fehler (andere Fanseiten runden anders). | bleibt |
| Dunkelspeerinseln (Schlachtfeld) | Optional; Karte zeigt bisher keine Schlachtfelder. | nicht umgesetzt |
