# Datenprüfung gegen Forever-Quellen – 07.12.2026

Status: sichere Korrekturen umgesetzt am 07.12.2026; offene Punkte unten zur Besprechung. Zonenstufen ausgenommen (Wunsch des Nutzers: im Netz widersprüchlich).
Anlass: vier externe Prüfberichte zur Karte (vom Nutzer geliefert, Desktop):
- ChatGPT: `wow-forever-kartenpr-fung-6b1711b7.md`
- Gemini: `wow-forever-kartenanalyse-a4e32486.md`
- Perplexity: `recherchiere-in-wie-fern-diese-karte-f-r-das-spiel-7065435c.md`
- Claude: `WoW_Forever_Kartenpruefung_07-12.md`

Sicherheit: ● hoch (Spieldaten oder offiziell, zweite Quelle stimmt), ◐ mittel, ○ niedrig.

## Quellen
- Forever-Client 1.60.1.71139 (deDE), Tabellen AreaTable, AreaPOI, UiMap, UiMapAssignment, Map, TaxiNodes, TaxiPath (wago.tools, im Projekt unter `daten/roh/db2`). Gegenprobe Build 1.60.1.71309: für diese Tabellen inhaltsgleich (07.12.2026). [DATAMINING]
- Forever-Gelände: Gebiets-IDs je Geländeabschnitt aus den ADT-Dateien des lokalen Clients (`daten/abgeleitet/hoehe_<Karte>.npz`), daraus Lage und Nachbarn der Gebiete. [DATAMINING]
- Forever-Weltkarte Azeroth (Client-Grafik der Karte 947). [DATAMINING]
- Leatrix Maps 1.60.39 (1st December 2026), neu eingelesen am 07.12.2026: gegenüber 1.60.35 keine inhaltliche Änderung an Symbolen und Stufen. [Add-on, aus Client-Daten]
- Wowhead Forever: Weltkarte (wowhead.com/forever/de/world-map), Zonenliste (wowhead.com/forever/zones), Suche „skycutter“, abgerufen 07.12.2026. [DATAMINING]
- Guides zur Insel Zephras, abgerufen 07.12.2026 [COMMUNITY]:
  - warcrafttavern.com/forever/guides/zephras-isle-walkthrough/
  - warcrafttavern.com/forever/guides/how-to-get-to-ironforge-from-the-zephras-isle/
  - allthings.how/world-of-warcraft-how-to-get-to-zephras-isle-via-the-dalaran-skycutter/
  - allthings.how/the-magical-city-of-dalaran-how-to-leave-zephras-isle-in-world-of-warcraft/
  - gamer-guides.com/warcraft-forever/zephras-isle-to-stormwind-orgrimmar/
  - playnews.gg/en/guides/how-to-leave-zephyr-island-in-wow-forever-how-do-you-get-to-stormwind-or-orgrimmar

## Behauptungen der Berichte

| Behauptung | Bericht | Befund | Beleg | Sicherheit |
|---|---|---|---|---|
| Kontinente: Kalimdor und Östliche Königreiche, dazu die Insel Zephras | alle | **Richtig**, so auf der Karte. Zephras ist eine eigene Karte (UiMap 2521 „Insel Zephras“, Elternkarte Azeroth 947; Spielwelt 2991). | UiMap, UiMapAssignment | ● |
| Zephras-Darstellung als schematisch kennzeichnen | ChatGPT | **Berechtigt.** Die Insel liegt auf keiner Blizzard-Karte von Azeroth; unsere Lage ist gewählt. Bisher stand das nur in der Infotafel, jetzt auch am Zonennamen („eigene Karte · Lage schematisch“). | UiMapAssignment (2521 ohne Lage auf 947) | ● |
| Karte beruht auf einer Cataclysm-Weltkarte (Mahlstrom, Routen) | Gemini | **Falsch.** Die Karte ist aus dem Gelände des Forever-Clients gerechnet. Den Mahlstrom zeigt auch Blizzards eigene Forever-Weltkarte von Azeroth. | ADT-Gelände, Client-Weltkarte 947 | ● |
| Shen'dralas fehlt | ChatGPT, Perplexity | **Falsch.** Zone vorhanden (UiMap 2652, NEU). Der Name erscheint erst ab Zoom ≈ 2,0 (Regel: Zonenbreite × Zoom > 90; Shen'dralas ist mit 45,8 px die schmalste Zone). Daher wirkt sie in der Übersicht „unsichtbar“ (→ Frage 1). | UiMap, karten.js | ● |
| Shen'dralas liegt südlich von Desolace / zwischen Mulgore, Desolace und Feralas | ChatGPT / Gemini, Perplexity | **Gemini/Perplexity genauer:** grenzt laut Gelände an Feralas, Desolace und Mulgore. Das Tal der Knochen (AreaTable 2657) gehört jetzt zu Shen'dralas. | ADT-Gebiets-IDs, AreaTable | ● |
| „Berg Hyjal“ | Gemini | **Client-Name ist „Hyjal“** (UiMap 2482, AreaTable 616). Grenzt an Winterquell und Teufelswald. Unsere Raid-Hinweise sagten noch „Berg Hyjal“ → korrigiert. | UiMap, AreaTable, ADT | ● |
| Nachbarn der Flusslande | ChatGPT, Gemini | **Je teilweise richtig.** Laut Gelände grenzen die Flusslande an Sümpfe des Elends, Rotkammgebirge, Ödland, Brennende Steppe und Sumpfland. Karte war schon richtig (aus dem Gelände gezeichnet). | ADT-Gebiets-IDs | ● |
| Orte der Flusslande fehlen (u. a. Hafen von Powderfuse) | Gemini | **Teilweise berechtigt.** Die neuen Forever-Zonen haben im Client keine Ortsmarken (AreaPOI); unsere Ortsebene kam nur aus AreaPOI. Ergänzt: Teilgebiete mit Gasthaus (siehe „Umgesetzt“). Bolder'ok (AreaTable 16726, Oger-Lager) nicht aufgenommen: kein Gasthaus, kein Flugpunkt. | AreaTable, ADT, Gasthausdaten | ● |
| Neuer Hafen im Westen von Sturmwind | Gemini | **Richtig.** Forever-neue Ortsmarke AreaPOI 8825 und Gebiet AreaTable 17203, beide „Hafen von Stormwind“ (Teil von Sturmwind). Das Schiff nach Auberdine war schon auf der Karte; der Ortsname ist ergänzt („Hafen von Sturmwind“, Lage der Ortsmarke). | AreaPOI, AreaTable, Leatrix | ● |
| Änderungen in Tirisfal, Neu-Avalon (Östliche Pestländer) | Gemini | **Richtig, keine Änderung nötig.** Echte Forever-Teilgebiete; das Land ist im Gelände gezeichnet. Teilgebiete beschriftet die Karte grundsätzlich nicht. Neu-Avalon gibt es zusätzlich als Instanz auf eigener Karte (AreaTable 16371); die gehört nicht auf die Weltkarte. | AreaTable (16335, 16371), ADT | ● |
| Dalaran im Alteracgebirge | Gemini | **War schon auf der Karte** (Dungeon Dalaran, Himmelsschneider-Anleger). | Leatrix, AreaTable | ● |
| Gilneas und Uldum | Perplexity | **Richtig nicht auf der Karte:** nur als möglicher späterer Ausbau erwähnt. Gilneas ist im Gelände vorhanden, aber absichtlich nicht gezeichnet (wie GM-Insel und Gillijim). | Perplexity-Quellen, karte_felder.py | ● |
| Flugpunkt Hafen von Powderfuse unsicher | Claude | **Bleibt weg.** TaxiNodes hat zwei vorbereitete Einträge „Hafen von Powderfuse, Flusslande“ (3274 Windreiter, 3275 Greif) und eine Altlast (3208 „zzOLD…“). Keiner hat Flugrouten (TaxiPath), und das Fraktionsbit fehlt (Flags 1024; aktive Flugpunkte haben 1025 = Allianz oder 1026 = Horde). Derzeit also nicht anfliegbar; bei Client-Updates erneut prüfen. | TaxiNodes, TaxiPath | ● |
| Daten veraltet seit Leatrix-/Client-Update | Claude | **Keine Änderung.** Leatrix 1.60.39 inhaltsgleich, Client 71309 in den genutzten Tabellen gleich. | s. Quellen | ● |
| Lage der neuen Raids Tiefengrabhügel und Hyjalgipfel | Claude | **Bleibt ungefähr** (so gekennzeichnet). Genaue Eingänge erst nach der Öffnung am 09.12.2026. | Blizzard-Raidübersicht | ◐ |

## Eigene Funde (in keinem Bericht)

| Fund | Befund | Beleg | Sicherheit |
|---|---|---|---|
| Meeresname „Die Südsee“ | Client: „Die südlichen Meere“ → auf der Karte „Die Südlichen Meere“ (groß wie „Das Große Meer“). | AreaTable 2317, 2338 (SouthSeas) | ● |
| Reisen zur Insel Zephras hießen „Boot“/„Zeppelin“ | Es sind fliegende Schiffe: „Himmelsschneider von Dalaran“ und „Himmelsschneider von Mulgore“ (Client-Name; Guides sagen „skycutter“). Abflug in Dalaran bzw. Mulgore (Lage der Anleger laut Leatrix), Ankunft an den Himmelsdocks von Valanaar. | Map 3217, 3218; AreaTable 16628; Guides (s. Quellen) | ● |
| Reisenamen „nach Der …“, „nach Die …“ | Grammatik korrigiert: „Boot zum Hafen von Menethil“, „Bahn zum Zwergendistrikt“, „zur Insel Zephras“. Lage der Seewege unverändert. | – | ● |
| Hyjalgipfel-Hinweis „Dunkelflüsterschlucht“ | Client-Name: „Die Flüsternde Schlucht“ (Winterquell). | AreaTable 2256 | ● |
| Gasthäuser ohne Ortsnamen | 9 Gasthäuser hatten keinen Ort; jetzt mit Teilgebiet laut Gelände (z. B. „Gasthaus Burg Farholde“). Gastwirtin Heather → Späherkuppe. Adarien (Shen'dralas) steht in keinem Teilgebiet und bleibt ohne Ort. | ADT-Gebiets-IDs, AreaTable | ● |

## Gegenprüfung (frischer Prüfer, 07.12.2026)
31 Aussagen ohne Befund an Client-Tabellen und Kartendaten bestätigt. 7 Ungenauigkeiten gemeldet, 6 eingearbeitet: Powderfuse-Einträge genauer, Abflug der Himmelsschneider nur noch so weit belegt, Himmelsdocks von Valanaar, zweiter Beleg für den Hafen von Stormwind, Neu-Avalon-Instanz, Zoom-Angabe. Nicht übernommen: „Barackenmeister Harlan ist kein Gastwirt“ – laut Prüfung vom 01.12.2026 trägt er bei Wowhead den Titel „Innkeeper“. Nicht prüfbar ohne Geländedaten: Nachbarschaften und Lagemitten aus dem ADT-Gelände; zwei Guides waren für den Prüfer nicht lesbar.

## Umgesetzt (07.12.2026)
- Neue Orte (Ebene „Orte & Dörfer“, suchbar, Kennzeichen „neu“): Burg Farholde, Rog'mar, Hafen von Powderfuse (Flusslande); Holderwild, Gipfel der Ewigkeit (Hyjal); Shen'dar, Valanaar (Insel Zephras); Hafen von Sturmwind. Name aus AreaTable (deDE), Lage = Mitte des Teilgebiets laut Forever-Gelände; Hafen = Lage der Ortsmarke AreaPOI 8825. Daten: `daten/ergaenzungen.json` („orte“).
- Zonenname der Insel Zephras mit Zusatz „eigene Karte · Lage schematisch“ (Bildschirm und Druck).
- Meeresname „Die Südlichen Meere“ (Gemälde und Druck; Quelltext der Holzkarte).
- Zephras-Verbindungen als „Himmelsschneider“ (Name, Infotafel „Himmelsschneider (fliegendes Schiff)“, eigene Quellenzeile); Symbol und Linie bleiben wie bei Leatrix. Daten: `reisen_namen`.
- Grammatik der Reisenamen (zum/zur), Raid-Hinweise (Hyjal, Die Flüsternde Schlucht), Gasthaus-Orte.
- Leatrix 1.60.39 eingelesen, Datenstand 07.12.2026.
- Geprüft im Browser: Übersicht, Zoom 4, 9 und 14, Druckvorschau A4 (ganz Azeroth).

## Offen, zur Besprechung
1. **Zonennamen in der Übersicht:** Shen'dralas und 19 weitere kleinere Zonen (z. B. Rotkammgebirge ab Zoom 1,85, Sümpfe des Elends ab 1,75) zeigen ihren Namen je nach Größe erst ab Zoom 1,0 bis 2,0. Sollen neue/kleine Zonen schon in der Übersicht beschriftet werden?
2. **Hafen von Sturmwind:** Der Ortsname liegt im Stadtgebiet und wird in jeder Zoomstufe vom Sturmwind-Symbol verdeckt (über die Suche erreichbar). Lösung wäre ein Ausweichen der Ortsnamen oder ein kleineres Stadtsymbol im tiefen Zoom.
3. **Holzkarte:** Das eingefrorene Rasterbild (Stand 6846bc7) zeigt noch „Die Südsee“. Wird beim nächsten Neurendern der Holzkarte korrigiert (Quelltext ist schon geändert).
4. **Raid-Eingänge** Tiefengrabhügel und Hyjalgipfel nach dem 09.12.2026 genau eintragen.
5. **Gilneas** bleibt absichtlich weg, solange es in Forever nicht spielbar ist.
