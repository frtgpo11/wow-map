# Technik & Übergabe

Stand 30.11.2026. Für neue Chats: erst `CLAUDE.md`, `PROJECT_STATE.md`, dann diese Datei lesen. Hier steht, wie die Karte gebaut ist, wo man was ändert und welche Fallen es gibt.

## Arbeitsweise (ab 30.11.2026)
- **Ein Feature nach dem anderen**, jeweils in einem eigenen, schlanken Chat.
- Als Nächstes: **ein einziges Design** fertig und gut machen. Dazu gehören Optik, alle Symbole (Icons) und die Linienstärken aller Routen (Flug, Schiff, Zeppelin, Bahn, Portal). Die anderen Designs bleiben, wie sie sind.
- Entschieden (30.11.2026): zuerst **Gemälde** als A0-Poster. Beschlüsse und Abnahme-Checkliste stehen in `PROJECT_STATE.md`.
- Ergebnis immer selbst im Browser prüfen: Übersicht, Zoom 4, Zoom 14 und Druckvorschau.
- **Rendern sparsam (Beschluss 01.12.2026, Tokens sparen):** Solange ein Design noch entworfen wird, nur Vorschauen rechnen – Gesamtansicht in niedriger Stufe (z. B. `stil_holzkarte.py gesamt <ziel> 2`, ≈ 1 min) und höchstens ein Ausschnitt (`muster`); je Änderungsrunde nur 1–2 Bilder ansehen, Wünsche bündeln. Stufe 8 (Viewer) nur für Zwischenstände, die der Nutzer im Viewer sehen will. Stufe 16 erst ganz am Ende nach Abnahme der Optik, einmalig im Hintergrund. Lange Läufe nicht pollen, sondern auf die Fertig-Meldung warten.

## Aufbau
```
werkzeuge/   Python-Bauskripte (Client lesen, Daten bauen, Designs rendern)
daten/       roh/ (DB2-CSV, Kacheln, Minimap – teils gitignored), abgeleitet/ (gitignored, neu baubar),
             deutsche_namen.json, ergaenzungen.json, privat/ (gitignored, Holzkarten-Fotos)
docs/        die Seite (GitHub Pages): index.html, app.js, stil.css, daten/*.js, karten/, bilder/, schriften/
referenz/    Fotos der gekauften Holzkarte (gitignored, nur Stilvorlage)
```
Lokal testen: `python -m http.server 8765 --directory docs`, dann http://localhost:8765/. Ein Doppelklick auf `docs/index.html` geht auch.

## Koordinaten
- Karten-Pixelraum: **1002 × 668** (`W`, `H` in app.js) = Azeroth-Weltkarte (UiMap 947). Alle Positionen in `orte.js` und `karten.js` liegen in diesem Raum.
- Spielwelt → Azeroth-Pixel: linear über UiMapAssignment.
- Die Insel Zephras (Karte 2991, eigene Welt) wird schematisch über Zone 2521 westlich von Lordaeron eingeblendet.

## Viewer (`docs/app.js`, `docs/stil.css`, `docs/index.html`)
- **Zoom/Pan:** `#welt` bekommt `transform: translate(tx,ty) scale(s)`. Der Zustand steht in `Z` (s, tx, ty, design, fraktion, ebenen, preset). Höchster Zoom: `sMax = 48`.
- **Ebenen im DOM:**
  - `#ebene-bild`: Kartenbilder
  - `#ebene-linien`: SVG-Routen
  - `#ebene-marker`: HTML-Marker
  - `#ebene-deko`: SVG mit Rahmen, Meeresnamen, Mahlstrom und Titel. Ab `Z.s > 5` wird sie ausgeblendet, weil der Browser sie sonst nicht mehr schafft.
- **Symbole (Icons):**
  - Kartensymbole: `SYM` (app.js, oben). Das sind Inline-SVGs mit 24er-viewBox, je Typ eine Funktion mit Farbe: dungeon, raid, komplex, flug, boot, zeppelin, bahn, portal, geist, stadt, zone, ort.
  - Farben: `FARBE`.
  - Ebenen-Legende: `EBENEN[].sym`.
  - Eigene Markierungen: `MSYM` / `MFARBE`.
  - Die Marker entstehen in `baueMarker()` über `mk(klasse, pos, html, ebene, {minS, maxS, nameAb, fraktion, eintrag})`. `minS`/`maxS` steuern, ab bzw. bis zu welchem Zoom ein Marker sichtbar ist; `nameAb` steuert, ab wann der Name daneben erscheint.
  - Gemälde nutzt Ingame-Medaillons statt der SVGs: `MED` (app.js) mit `RING` (Ringfarben), `LFG` (Instanzname → Dungeonbild), `STADTBILD`; Bilder `docs/bilder/symbole/*.webp`, erzeugt von `hole_symbole.py` (`VERWENDET`). Neue Instanz mit Client-Bild: in `LFG` und `VERWENDET` eintragen.
  - Größe (Zoomregel seit 30.11.2026): `--inv = invFuer(s) = symFaktor(s)/s`, `symFaktor = clamp(SYM_MIN, SYM_A·s, SYM_MAX)`. CSS-Grundgrößen in stil.css sind auf A0 ausgelegt (1 px ≈ 0,26 mm). Im Druck: `aktualisiereSichtbarkeit(true)` zeigt alle Namen.
  - Schriften: `WoW Titel` (Morpheus lokal → Metamorphous → Cinzel) und `WoW Text` (Friz Quadrata lokal → Marcellus) per `@font-face`-Fallback in stil.css.
- **Routen:**
  - `baueLinien()` zeichnet zu jeder Route einen Pfad `unterlage` (dunkler Schatten) und darüber die Linie.
  - Zoomregel (seit 30.11.2026): Jede Routenart hat in `stil.css` `--w` (Stärke in Kartenpixeln, ausgelegt auf A0 quer, 1 Kartenpixel ≈ 1,19 mm), `--min` und `--max` (Bildschirm-px). Daraus wird `--sw = clamp(min·--i, w, max·--i)`; `--i` = `--linv` = 1/Z.s (im Druck m/s). Strichmuster sind Vielfache von `--sw`.
  - Flugrouten tragen die Klasse `f-<fraktion>`; Farben `--linie-flug-allianz/-horde/-neutral`.
  - Lücken an Namen: Alle Routen liegen in `<g mask>`; `namenRechtecke(inv)` berechnet die Namensflächen aus den ungedrehten Maßen der Marker, `fuelleMaske()` schreibt sie in die Maske. Läuft in `aktualisiereSichtbarkeit()`, nach `baueLinien()` und je Druckseite mit eigener Masken-ID.
  - Farben je Design: CSS-Variablen `--linie-flug/-boot/-zepp/-bahn/-portal` in `.design-<name>`.
- **Designs:**
  - Knopfleiste in index.html, `setzeDesign()`, Klasse `design-<name>` an `body`. Dort hängen alle designspezifischen Farben (Variablen, Labels, Unterlage).
  - Namen: `ingame`, `holz`, `pergament`, `nacht`, `gemaelde`; dazu `holzfoto`, nur privat und nur lokal sichtbar.
  - Wählbar ist nur, was in `DESIGNS_AKTIV` (app.js, oben) steht – derzeit `gemaelde` und `holzkarte`. Bei nur einem Eintrag ist der ganze Bereich „Design“ (`#design-bereich`) ausgeblendet. Zum Wiedereinblenden einfach Namen ergänzen.
- **Bildkacheln / Auflösungsstufen:**
  - Jedes eigene Design hat eine Übersicht `karten/design_<n>.webp` (3006 × 2004) und Kacheln `karten/design_<n>/<S>/<spalte>_<zeile>.webp`. Bei Stufe S liegen S × S Kacheln vor, jede 1002 × 668 px groß.
  - `docs/daten/stufen.js` (online, Stufen 8 und 16) und `docs/daten/hd.js` (nur lokal, gitignored, Stufen > 16 und holzfoto) sagen dem Viewer, welche Stufen es gibt.
  - `waehleStufe()` / `ladeKacheln()` laden nur die sichtbaren Kacheln. `stufenAufraeumen()` blendet gröbere Stufen aus, sobald feinere die Ansicht decken.
  - `.ebene-bild { isolation: isolate }` ist nötig, sonst verdecken die Kacheln die Beschriftung.
- **Ingame-Design:** Blizzards Zonenbilder (`karten/z_*.webp`, `k_*`, `s_*` = Zonen, Kontinente, Städte), gebaut von `baue_karten.py`. Schärfer geht es nicht, die Auflösung ist durch Blizzards Grafik begrenzt.
- **Beschriftung der eigenen Designs:**
  - Zonennamen erscheinen, sobald Zonenbreite (Kartenpixel) × Zoom > `ZONENNAME_PX` (45, seit 09.12.2026; vorher 90). In `entzerre()` werden Zonennamen nach Zonenbreite platziert, große zuerst; kleine weichen aus oder fallen bei Platzmangel weg.
  - Zonennamen und Orte sind HTML-Text, Meeresnamen stehen im Deko-SVG. Nichts davon ist ins Bild gerechnet, deshalb bleibt alles bei jedem Zoom scharf.
  - Holz nutzt die Schrift Uncial Antiqua (`docs/schriften/`, OFL); die übrigen Designs nutzen Cinzel und Marcellus.
- **Cache:** Skripte und CSS in index.html tragen `?v=2026113001`. Nach Änderungen an app.js, stil.css oder den Daten-JS hochzählen, sonst zeigt der Browser alte Stände.
- **Weitere Funktionen:** Suche (`INDEX`, `TYPEN`), Teilen-Link (Hash), eigene Markierungen (localStorage `wowmap.markierungen.v1`, Link-Parameter `m`), Druck (`FORMATE`, `druckSeiten`, `baueDruck`; der Druck wählt die Stufe nach `sd.s*3`).

## Daten (`docs/daten/orte.js`, `karten.js`)
- Gebaut von `werkzeuge/baue_daten.py` aus:
  - DB2-CSV (`daten/roh/db2/`, wago.tools, Build 1.60.1.71346, deDE; seit 09.12.2026, vorher 71139)
  - Leatrix Maps 1.60.39 (`lies_leatrix.py` → `daten/abgeleitet/leatrix.json`)
  - `daten/ergaenzungen.json` (Instanzauswahl, neue Raids, Hinweise). Raids nur laut Blizzard-Raidübersicht; Raids, die nur im Client stecken (MC, BWL, ZG, AQ, Naxx), nicht aufnehmen.
  - Zonenstufen mit Beleg abweichend von Leatrix: Feld `zonen_stufen` (Stufe + Hinweis, erscheint in der Infotafel).
  - Fahrwege (seit 09.12.2026, Bericht `recherche/fahrwege_2026-12-09.md`): Schiffs- und Zeppelinlinien folgen ihrem Weg aus dem Client (`setze_fahrwege` in baue_daten.py). An Land und an der Küste gilt `TaxiPathNode` (Halte = Knoten mit Delay > 0, liegen genau auf den Leatrix-Anlegern). Über das Meer zwischen den Kontinenten gilt `LoadingScreenTaxiSplines`, die rote Linie des Ladebildschirms: Locx/Locy 0..1 im Azeroth-Kartenraum, **y von unten gezählt**; Bein k ist der k-te Kontinentwechsel in Knotenreihenfolge. Feld `transportwege` in ergaenzungen.json: `abschnitt` wählt je Pfad Hin- oder Rückweg, `nicht_genutzt` schließt Pfade aus (295). Linien ohne Fahrweg (Himmelsschneider Zephras) bleiben Bögen und biegen vom Mahlstrom weg. `glatt()` in app.js begrenzt die Bézier-Stützpunkte auf ein Drittel des Abschnitts, sonst entstehen Schleifen, wo dichte Hafenknoten auf lange Ladebildschirm-Abschnitte treffen.
  - Seewege: `python werkzeuge/seewege.py` war bis 08.12.2026 der Weg für Schiffslinien über das Meer. Jetzt ist es nur noch Rückfall für Linien ohne Fahrweg im Client (derzeit keine). Es schreibt Wegpunkte nach `seewege` (Feld derzeit leer).
  - Orte der neuen Zonen: Feld `orte` (Name aus AreaTable, Lage `welt` = [Karte, x, y] oder `zonenpos`). Die neuen Forever-Zonen haben keine AreaPOI-Ortsmarken; aufgenommen sind Teilgebiete mit Gasthaus. Gasthaus-Ort mit Feld `ort` festlegen.
  - Reisenamen mit Beleg abweichend von Leatrix: Feld `reisen_namen` (Schlüssel = englischer Leatrix-Name; setzt `name` und `art_text` für die Infotafel, `name_client` bleibt der Leatrix-Name).
  - Dungeonstufen: Feld `gruppensuche` in ergaenzungen.json → `GroupFinderActivity.csv` (Kategorie 2 vor 114; 114 enthält Season-of-Discovery-Reste). Zonenstufen = Questlevel je Zone aus `daten/zonen_questlevel.json` (seit 17.12.2026; erzeugt von `werkzeuge/pruefe_questlevel.py --schreibe` aus einer Kopie von `NaowhForever_DiscoveryData/Quests.lua` in `recherche/quellen/addon/`; bei neuem Add-on-Stand Kopie ersetzen und neu erzeugen); Leatrix liefert sie nicht mehr, die Gruppensuche hat dort absichtlich breite Spannen.
- Inhalt von `orte.js`: `zonen`, `siedlungen`, `hauptstaedte`, `instanzen`, `flugpunkte`, `flugrouten`, `reisen`, `reiselinien`, `geistheiler`.
- Namen (Beschluss 09.12.2026: wie im deutschen Forever-Client): baue_daten.py nimmt Zonen-, Stadt- und Kontinentnamen bei jedem Lauf frisch aus UiMap (auch für karten.js), Flugpunkte aus TaxiNodes (Name wie am Flugmeister), Dungeons aus ergaenzungen.json (dort Client-Namen eintragen; `leatrix` ist nur der Suchschlüssel in den Leatrix-Daten). `deutsch()` / `deutsch_text()` arbeiten nach `daten/deutsche_namen.json`: `ersetzen` hat nur noch Stormwind → Sturmwind; `alte_namen` führt alte deutsche Namen aus Leatrix (z. B. „Düstermarschen“) auf den Client-Namen zurück, außer der alte Name steckt selbst in einem Client-Namen („Der Tempel von Atal'Hakkar“). Suchbegriffe: `name_client` (Name vor dem Ersetzen) und `name_alt` (alter deutscher Name, z. B. Eisenschmiede). Falle: Stadt- und Dungeonsymbole hängen am angezeigten Namen (`STADTBILD`, `LFG` in app.js) und müssen bei Namensänderungen mitgezogen werden. Danach Grammatik: „nach Der/Das“ → „zum“, „nach Die“ → „zur“.

## Client-Dateien über Pfad, Schriften, Symbole
- `casc_lokal.Casc().fid(pfad)` / `.lese_pfad(pfad)` finden Dateien über den Namens-Hash im Root (Jenkins hashlittle2), z. B. `Fonts\FRIZQT__.TTF`, `Interface\LFGFrame\LFGIcon-Deadmines.blp`. Eine Listfile ist nicht nötig, man muss den Pfad aber kennen.
- `python werkzeuge/hole_symbole.py`: Blizzard-Schriften → `docs/schriften/privat/` (Lizenzschrift, gitignored, nie pushen), Symbole BLP → PNG → `daten/roh/symbole/` (gitignored).
- `ObjectIconsAtlas.blp` nutzt BLP-Kodierung 3, die Pillow nicht liest (bisher nicht gebraucht).
- Musterblatt zur Auswahl: `docs/muster/index.html` (gitignored, lokal unter /muster/).

## Design „Holzkarte“ (`werkzeuge/stil_holzkarte.py`, seit 01.12.2026)
- Eigene Umsetzung im Stil der gekauften Lasercut-Holzkarte (Fotos nur Stilvorlage). Grundidee: **Schwarz wird nicht gemalt, es entsteht aus der Struktur.** Die Karte ist ein Höhenmodell `H` in Lagen (≈ 3 mm): Grundplatte (unter dem Mahlstrom rot), 4 Hochsee-Lagen aus dem globalen Landabstand (`meeresabstand_global()`, Cache `daten/abgeleitet/holz_meeresabstand.npy`), 6 Küstenlagen, Land darüber, Gebirgsstücke noch höher.
- Licht von rechts oben (`LICHT_ZU`): Schlagschatten per Strahlverfolgung (`schlagschatten`), Verschattung in Spalten (`spaltenschatten`), verkohlte Schnittkanten. Flüsse sind Klüfte im Land, Meeres-Aussparungen kometenförmig entlang der Strömung (`stroemung`, `pinselstriche`; spiralförmig am Mahlstrom, Gradient analytisch → keine Naht).
- Gebirge: Stücke aus gravierten Pyramiden (`pyramiden`, Größe ≈ 5 Azeroth-Pixel wie auf dem Original), kleine Flecken entfernt. Sumpf-Waben über Kantendichte zu Land (`sumpfnetze` + Dichteregel).
- Dekoration (`dekoration`, eigener Entwurf): Rahmen mit Flechtwerk-Ecken auf Unterplatte, Schilder `SCHILDER` (Titel, Kalimdor, Östliche Königreiche), `KOMPASS`, `WAPPEN` (Gravur aus `daten/roh/symbole/Timer_*-Logo.png`, von `hole_symbole.py`), `MEERE` eingraviert. Positionen in Azeroth-Pixeln.
- Aufrufe: `python werkzeuge/stil_holzkarte.py muster [ziel] [varianten]` (Ausschnitt Östliche Königreiche Süd), `… gesamt [ziel] [S] [variante]` (ganze Karte), Kacheln wie alle Designs: `python werkzeuge/stile.py holzkarte 8` (Stufe 8 ≈ 30 min, Stufe 16 deutlich länger → im Hintergrund).
- Viewer: Design `holzkarte`; Beschriftung per CSS „eingraviert“ (dunkle Rille, Lichtkante unten links, Uncial Antiqua).

## Design „Gemälde“ (`werkzeuge/stile.py`, Funktion `gemaelde`) – Stand 01.12.2026
- Grundlage: Minimap-Kacheln des Clients + Höhen/Wasser aus den ADT-Dateien (`karte_felder.felder`).
- `minimap_bereinigt()` bereitet die Minimap auf: Lücken (fast schwarz) aus der Umgebung füllen; Grundfarbe als weicher Verlauf (feines Muster bleibt, `nblur` nur über Land); kräftiger Pinselübergang im Band um Gebietsgrenzen und gerade Farbsprünge (`gerade_kanten`); dunkle Kleinst-Flecken entfernen. Hauptstädte (`HAUPTSTADT_GEBIETE`) sind vom Pinselband ausgenommen.
- In `gemaelde()`: Relief an geraden Felskanten/Grenzen weicher; Seen/Flüsse ohne Gischt mit dunklem Uferrand, Tiefe und Schimmer; Flachwasser im Meer aus der echten Wassertiefe (`F['hoehe']` unter Wasser); Wege leicht hervorgehoben (Tophat auf der Minimap); Gemälde-Charakter (dezente Wolkenschatten, Leinwand/Pinsel, Sättigung ×1,12). Eine „einheitliche Palette“ machte die Farben blass und wurde wieder entfernt – der Nutzer will kräftige Farben. Kein Schnee auf Gipfeln (wäre Verfälschung).
- Probe ohne Volllauf: `PROBE=<ordner> python werkzeuge/stile.py gemaelde probe 1 3 8` (und `2 3`) = Eschental/Steinkrallengebirge/Brachland/Durotar; Vergleichsbild `docs/muster/gemaelde_probe.jpg` (lokal).
- Schärfe auf A0 (1 Kartenpixel ≈ 1,19 mm, Minimap ≈ 1 m je Pixel, 1 Kartenpixel ≈ 44,8 m): Stufe 8 ≈ 170 dpi, Stufe 16 ≈ 340 dpi (Druckqualität), Stufe 32 ≈ 680 dpi (≈ alles, was die Minimap hergibt; nur lokal). Der Druck wählt die Stufe automatisch (`sd.s*3`), bei A0 also 16.
- „Vektorgrafik“-Wunsch der Mitbewohner: Hintergrund bleibt Raster (gemalt), aber Schrift, Linien, Symbole-Ränder liegen als HTML/SVG darüber und bleiben beim Druck über „Als PDF speichern“ Vektor; Raster in Stufe 16 reicht für A0.

## Design-Renderer (`werkzeuge/`)
1. `hole_minimap.py`: holt die Minimap-Kacheln aus dem Client nach `daten/roh/minimap/<map>/` (gitignored).
2. `hole_hoehen.py`: liest aus den ADT-Dateien des Clients Höhen (MCVT), Gebiets-IDs (MCNK 0x34) und Wasserpegel (MH2O) und schreibt sie nach `daten/abgeleitet/hoehe_<map>.npz`, für die Karten 0, 1 und 2991.
3. `karte_felder.py`: `felder(S, spalte, zeile, R)` liefert für eine Kachel die Felder Höhe, Land, Zone, Grenze, Minimap und Meter je Pixel.
   - `AUSGESCHLOSSEN` enthält Entwicklergebiete (GM-Insel, Gilneas, Gillijims Insel).
   - Eine Sonderregel behandelt die schwebende Insel Zephras.
4. `stile.py`: eine Funktion je Design (`holz`, `pergament`, `nacht`, `gemaelde`), dazu `DESIGNS` und `RAND`.
   - Hilfsfunktionen: Rauschen, `linie`, `kuesten_abstand`, `relief`, `hoehenlinien`, `symbole`, `zeichne_berge`, `zeichne_baeume`.
   - Alle Kacheln teilen dasselbe globale Rauschen und denselben Rand, deshalb gibt es keine sichtbaren Nähte.
   - Aufrufe:
     - `python werkzeuge/stile.py holz 8`: einzelnes Design, ganze Stufe.
     - `python werkzeuge/stile.py holz,pergament,nacht,gemaelde 16`: mehrere Designs.
     - `python werkzeuge/stile.py holz probe <spalte> <zeile> <S>`: Probekachel (Umgebungsvariable `PROBE`).
   - Stufe 16 braucht für alle Designs mehrere Minuten (12 Prozesse). Lange Läufe im Hintergrund starten.
5. Danach schreibt `schreibe_hd()` die Dateien `stufen.js` und `hd.js` neu. Zuletzt die `?v=` in index.html hochzählen.

Der Speicherbedarf liegt bei etwa 53 MB für `docs/karten` (Stufen 8 und 16). Stufe 32 wäre etwa viermal so groß und bleibt deshalb nur lokal (gitignored).

## Lageprüfung (`werkzeuge/pruefe_lage.py`, seit 09.12.2026)
- Nach `baue_daten.py` aufrufen: `python werkzeuge/pruefe_lage.py`. Mit `--build` sieht es zusätzlich auf wago.tools nach einem neueren Forever-Build und meldet, welche Tabellen aus `daten/roh/db2` sich geändert haben (lädt nichts ins Projekt). Schreibt `recherche/lagepruefung_<Datum>.md`.
- Vergleicht Flugpunkte mit TaxiNodes, Dungeons/Raids mit Map.Corpse und mit dem Dungeon Journal von NaowhForever (Lua-Dateien aus dem lokalen Forever-Client, Pfad `NAOWH`), Geistheiler mit dem Wowhead-Schnappschuss `daten/roh/wowhead/geistheiler_6491.json`, Gasthäuser mit den Rastgebiet-Auslösern (AreaTrigger), ergänzte Orte mit dem Gelände-Gebiet.
- Schwellen in Metern (`SCHWELLE`), begründete Abweichungen in `BEKANNT`. Was darüber liegt und nicht begründet ist, steht im Bericht unter „Offen“.
- Wowhead-Schnappschuss erneuern: wowhead.com/forever/npc=6491 im App-Browser öffnen (curl bekommt 403), `g_mapperData` auslesen und als `[UiMap, x, y]` speichern.
- **Im Spiel gemessen (stärkste Quelle, seit 09.12.2026):** eigenes Add-on `werkzeuge/addon/WoWMapMessung` (Interface 16001, SavedVariables `WoWMapMessungDB`). Es misst beim normalen Spielen die Position des eigenen Charakters wie Magic Paths (`karte` = UiMap, `x`/`y` 0–1, dazu Weltkoordinaten `kontinent`/`wx`/`wy` als Rückfall):
  - Geistheiler: Gespräch als Geist (NPC 6491, Gesprächssymbol 132054, `CONFIRM_XP_LOSS` oder Interaktion SpiritHealer). Friedhof: erste Position als Geist nach dem Freilassen, sobald sie nicht mehr die der Leiche ist (höchstens 20 s).
  - Gastwirt: Gespräch mit der Option „Gasthaus zum Zuhause machen“ (Symbol 132052) oder `CONFIRM_BINDER`. Flugmeister: geöffnete Flugkarte, dazu die TaxiNodes-ID des eigenen Flugpunkts.
  - Instanz-Eingang: letzte Außenposition vor dem Ladebildschirm (Probe alle 0,2 s, `PLAYER_LEAVING_WORLD`/`LOADING_SCREEN_ENABLED`), Name und MapID aus `GetInstanceInfo` nach `PLAYER_ENTERING_WORLD`; nur Gruppen- und Schlachtzugsinstanzen. Stand der Charakter still oder kam eine Beschwörungsanfrage, steht `teleport` daran (wird nicht ausgewertet).
  - Je Messung: `art`, `npc`, `name`, `karte`, `x`, `y`, `kontinent`, `wx`, `wy`, `gebiet`, `zeit` (Serverzeit), `build`, `anzahl` (dieselbe Stelle wird gemittelt). Fehler landen in `WoWMapMessungDB.fehler` und einmal im Chat. Befehle: `/wmm` (Stand), `/wmm hier` (Position), `/wmm stumm`.
  - APIs geprüft gegen die Blizzard-Quelle des Forever-Clients: github.com/Gethe/wow-ui-source, Zweig `forever` (folgt jedem Client-Build, am 09.12.2026 = 1.60.1.71346), Ordner `Blizzard_APIDocumentationGenerated`; dazu laufende Forever-Add-ons (Magic Paths, NaowhForever). Symbol-IDs mit `casc_lokal.Casc().fid(pfad)` aus dem Client. Keine API raten.
  - Einbau: Ordner `WoWMapMessung` nach `D:\Spiele\World of Warcraft\_forever_\Interface\AddOns\` kopieren. Das Spiel schreibt `WTF\Account\*\SavedVariables\WoWMapMessung.lua` beim Ausloggen oder bei `/reload`.
  - Auswertung in `pruefe_lage.py` (`MESSUNG`, alle Konten): Messungen unter 50 m werden gebündelt und zugeordnet – Flugmeister über die TaxiNodes-ID, Gastwirt über die NPC-ID, Instanz über die MapID (`MAP_ZU`, Map.csv; Teil-Instanzen zählen für ihr Kartensymbol), Geistheiler/Friedhof über den nächsten Kartenpunkt bis `ZUORDNUNG` (200 m). Schwellen wie oben, Instanz-Eingänge 150 m. Was im Spiel stimmt, steht in `BESTAETIGT`: Abweichungen anderer Quellen gelten dort als „im Spiel bestätigt“, bestätigte Punkte fallen aus „Im Spiel nachsehen“, ein bestätigtes „Lage ungefähr“ erscheint als Aufgabe unter „Offen“. Gemessene Punkte ohne Gegenstück und Abweichungen über der Schwelle stehen unter „Offen“.
  - Test ohne Spiel: `python werkzeuge/addon/teste_wowmapmessung.py` (braucht `pip install lupa`): Add-on in Lua 5.1 mit nachgebauter Spiel-API, dann Auswertung über `pruefe_lage.py --messung … --bericht …` in einen Temp-Ordner (der echte Bericht bleibt unberührt).

## Abgleich mit dem laufenden Spiel (`KartenExport` + `werkzeuge/pruefe_export.py`, seit 14.12.2026)
Nach jedem Patch wiederholen. Der Nutzer läuft dabei nicht herum, er loggt sich nur ein.

1. Add-on bereitstellen (macht Claude): Ordner `werkzeuge/addon/KartenExport` nach `D:\Spiele\World of Warcraft\_forever_\Interface\AddOns\` kopieren. `## Interface:` in der `.toc` an eine aktuelle Forever-`.toc` in diesem Ordner angleichen. War der Ordner neu, muss das Spiel neu gestartet werden.
2. Im Spiel (macht der Nutzer): in der AddOn-Liste der Charakterauswahl `KartenExport` aktivieren, einloggen, `/kartenexport`, danach `/reload`. Im Chat steht die Zahl der Karten und Gebiete.
3. `python werkzeuge/pruefe_export.py` (nimmt die neueste `WTF\Account\*\SavedVariables\KartenExport.lua`) → `karten-pruefung.md`, nur Abweichungen. Erst dem Nutzer zeigen, dann korrigieren.
4. Danach `KartenExport` in der AddOn-Liste wieder deaktivieren (Nutzer).

- Geprüft werden Kontinente, Zonen, Hauptstädte, Flugpunkte und Namen. Für Orte, Instanz-Eingänge und Anleger liefert das Spiel so keine Position.
- Der Bericht nennt Spiel-Build und Build der Kartendaten. Bei neuem Build auch `daten/roh/db2` erneuern (siehe `PROJECT_STATE.md`), sonst bleiben die Kartendaten alt.
- Flugpunkte, die Leatrix nicht führt: `flugpunkte` in `ergaenzungen.json` (TaxiNodes-ID + Fraktion laut Export), ohne Flugrouten.
- Die Darkspear-Inseln (UiMap 2524) stehen dauerhaft im Bericht: eigene Spielwelt (2997), der Client liefert keine Lage auf der Weltkarte.

## Bekannte Fallen
- Holzkarten-Foto: Kleine Flicken (Gravur-Reste) nicht mit fernem Meer + KI füllen (harte Rechteckkanten, graue Unschärfe), sondern mit `nachbar_fuellen.py` echte Nachbarfläche klonen; bei großen Flicken die Quelle von Hand vorgeben (`x0,y0,x1,y1@dx,dy`), sonst greift die Automatik Schrift oder Wappen. Abgelesene Koordinaten aus verkleinerten Ansichten immer mit Raster prüfen (Abweichungen bis 150 px).
- ComfyUI (Comfy Desktop, PyTorch ROCm 7.14) auf der RX 9060 XT: jede fp32-GPU-Rechnung (GEMM, Faltung, Attention) stürzt mit 0xC0000005 ab – auch mit Treiber 26.11.2 und PyTorch 2.11/2.12; fp16/bf16 laufen. Darum ComfyUI nicht aus der App, sondern über `werkzeuge/comfy_start_amd.py --port 8189 --bf16-unet --bf16-vae --bf16-text-enc …` starten (leitet fp32 auf bf16 um). Kartenausschnitte entfernen: erst `meer_fuellen.py` (echte Meeresstücke), dann `comfy_inpaint.py --denoise 0.5`; reines Inpainting (Stärke 1,0) malt Inselchen und Kritzelschrift.
- **Git-Identität:** Das Repo hat keine eigene. Committen mit `git -c user.name=… -c user.email=…`, die Werte wie im Projekt `../AH-Uebersicht`. Pushen klappt per SSH bzw. Deploy-Key.
- **Python-Patches:** Für Änderungen an Python-Dateien nicht mit Bash-Heredocs arbeiten, die Escapes brechen. Mit dem Edit-Tool arbeiten oder ein Patch-Skript als Datei schreiben.
- **Hintergrundjobs:** Nicht mit `&` starten, sondern mit `run_in_background`, sonst werden sie beendet.
- **Wasser:** Flache Gewässer erkennt man nur über die MH2O-Pegel, nicht über „Höhe > 0“. Un'Goro liegt unter dem Meeresspiegel.
- **Flüsse mit Gefälle:** Den unteren Pegel nehmen, sonst entstehen rechteckige Wasserflächen.
- **areaId:** Steht bei Offset 0x34, nicht 0x3C.
- **Gelände ohne Gebiets-ID:** Chunks mit Gebiet 0 gelten nur als Land, wenn sie nahe an spielbarem Gelände liegen oder als trockene Fläche direkt daran anschließen (Ahn'Qiraj). Isolierte Inseln mit Gebiet 0 sind Entwicklergebiete.
- **Platzhalter-Gelände:** Völlig flache Zellen auf exakt 0 m ohne Wasserpegel sind Meer (Streifen vor Azshara). Randzellen ohne Pegel neben Wasser ebenfalls.
- **Entzerren:** `entzerre(inv)` (app.js) läuft in `aktualisiereSichtbarkeit()`; ausgeblendete Elemente tragen `data-verdeckt`, Namen ohne Platz die Klasse `.weg`. Prüfen im Browser: Überlappungen per `getBoundingClientRect` zählen; im ausgeblendeten Browser-Fenster zeichnet die Seite nicht neu (erst Screenshot auslösen).
- **Instanz-Eingänge:** Der Client kennt nur den Punkt, an dem man nach einem Tod vor der Instanz steht (Map.Corpse). Portale sind serverseitig und stehen nicht in AreaTrigger. Neue Forever-Instanzen haben keinen Corpse-Punkt (-1, 0, 0); ihre Eingänge kommen aus Leatrix, NaowhForever und den Wowhead-Leitfäden (/way).
- **Holzkarte (Foto):** Ein gekauftes Kunstwerk. Nur lokal, nie pushen und nie weitergeben (siehe CLAUDE.md und .gitignore).

## Bekannte Restfehler (offen)
- Hyjalgipfel: Eingang laut Wowhead 89,0 / 32,0, laut NaowhForever 85,3 / 33,0 (130 m auseinander); auf der Karte „Lage ungefähr“, im Spiel prüfen.
- Die Tiefengrabhügel: drei Eingänge (Hyjal, Winterspring, Schwarzschlundfeste); die Karte zeigt nur Hyjal.
- 7 Geistheiler in alten Zonen kennt nur Wowhead (Liste im Prüfbericht); nicht übernommen, bis sie im Spiel bestätigt sind (Mess-Add-on, Spalte „im Spiel“ im Bericht).
