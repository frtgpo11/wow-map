# Changelog

## 01.12.2026
- Neues Design „Holzkarte“ für WoW Forever (werkzeuge/stil_holzkarte.py): Höhenmodell aus Sperrholzlagen mit Schattenwurf statt gemaltem Schwarz, Hochsee- und Küstenlagen, kometenförmige Aussparungen, roter Mahlstrom, Gebirge als Pyramiden-Stücke, Flüsse als Klüfte; Rahmen mit Flechtwerk-Ecken, Schilder (Azeroth, Kalimdor, Östliche Königreiche), Kompass, Wappen Horde/Allianz, eingravierte Meeresnamen. Abgestimmt an Draufsicht- und Schrägfotos der Holzkarte (nur Stilvorlage). Im Viewer als zweites Design wählbar, Beschriftung eingraviert.
- Holzkarte: Verdeckung der Gipfel korrigiert (Linien hinterer Gipfel schienen durch vordere), Stufe 8 neu gerechnet; stile.py nimmt die Prozesszahl aus der Umgebungsvariable PROZESSE.
- CASC: Fraktionswappen Interface\Timer\*-Logo für die Wappen-Gravur (hole_symbole.py).
- Schritt (d): Standardansicht = Poster (ohne Flugrouten, Geistheiler, kleine Orte, eigene Markierungen). Beschriftungen entzerrt (`entzerre()` in app.js): Platzierung nach Wichtigkeit, Namen weichen aus, Symbole rücken bei Platzmangel mit Führungslinie zur Seite; im A0-Druck alle Symbole und Namen ohne Überlappung. Reise-Namen auf der Karte gekürzt („Boot nach Auberdine“).
- Restfehler im Gemälde behoben (werkzeuge/karte_felder.py): Kerbe im Südwesten Silithus' (Gelände ohne Gebiets-ID um Ahn'Qiraj) und Strich im Meer vor Azshara (flaches Platzhalter-Gelände auf 0 m); Kacheln Stufe 8/16 neu gerechnet.

## 30.11.2026
- Grilling zum ersten fertigen Design: Gemälde als A0-Poster, Beschlüsse und Abnahme-Checkliste in PROJECT_STATE.md.
- Schritt (a): Designwahl ausgeblendet, nur noch Gemälde (Standard). Steuerung über `DESIGNS_AKTIV` in app.js; Dateien und Renderer der übrigen Designs bleiben. Alte Teilen-Links auf andere Designs landen bei Gemälde.
- Schritt (b): Routen wachsen mit dem Zoom (Stärke in Kartenpixeln, auf A0 ausgelegt, mit Unter-/Obergrenze am Bildschirm); Flugrouten in Fraktionsfarben, Legende folgt der Fraktion; eigene Strichmuster je Routenart; Linien setzen unter Namen aus (Maske, auch im Druck); Schiffslinien im Gemälde hell statt blau, damit sie sich von Allianz-Flugrouten abheben.
- Schritt (c) begonnen: CASC-Leser findet Client-Dateien jetzt über ihren Pfad (Namens-Hash); `werkzeuge/hole_symbole.py` holt Blizzard-Schriften (nur lokal, docs/schriften/privat/) und 74 Symbolkandidaten (daten/roh/symbole/); lokales Musterblatt docs/muster/ zur Auswahl von Schrift und Symbolen.
- Schritt (c) eingebaut: Ingame-Symbole als Medaillons (Dungeon-/Raidbilder aus der Dungeonsuche, Greif/Windreiter, Stadt-Portalsymbole, Anker, Zeppelin, Bahn) unter docs/bilder/symbole/; Zoomregel für Symbole und Schrift (wachsen mit, A0-Maß, Grenzen am Bildschirm); WoW-Schriften „WoW Titel“/„WoW Text“ (lokal Original, online Ersatz); im Druck alle Namen sichtbar.
- Ersatzschrift Metamorphous (Sorkin Type, SIL OFL) von github.com/google/fonts nach docs/schriften/ geladen, Lizenz in OFL-Metamorphous.txt.
- Übergabe für schlanke Folge-Chats: TECHNIK.md (Aufbau, Viewer, Renderer, Fallen, Restfehler), Fokus „ein Design nach dem anderen“ in PROJECT_STATE.md.
- Designs Holz, Pergament, Nacht, Gemälde komplett neu aus echten Client-Geländedaten (werkzeuge/hole_hoehen.py, karte_felder.py, stile.py): Höhen, Wasserpegel (MH2O) und Gebiets-IDs aus den ADT-Dateien; exakte Küsten, Seen, Flüsse und Zonengrenzen, kantenglatte Höhenlinien, gravierte Gebirgs- und Waldsymbole.
- Holzkarte im Stil der eigenen Holzkarte, aber geografisch exakt, mit deutscher Gravurschrift (Uncial Antiqua, OFL).
- Auflösungsstufen 8 und 16 online (bis A0 scharf), höhere Stufen nur lokal (daten/hd.js); gröbere Ebenen werden beim Zoomen ausgeblendet.
- Privates Design „Holzkarte (Foto)“ aus den eigenen Fotos (werkzeuge/baue_holzfoto_stapel.py, baue_holzfoto.py); Bilder nur lokal, nicht im Repository.
- Neues Design „Gemälde“: Gelände aus den Minimap-Kacheln des Forever-Clients (werkzeuge/hole_minimap.py), malerisch bearbeitet mit dunklem Meer, Flachwasser, Gischt und Mahlstrom (heute in stile.py); 8-fache Auflösung als Kacheln.

## 28.11.2026
- Projekt angelegt (nach _vorlage), Stilfotos nach referenz/holzkarte verschoben.
- wow.export 0.2.21 nach C:\Daten\Projekte\Tools\wow.export installiert.
- Git-Repo angelegt (Remote frtgpo11/wow-map, eigener Deploy-Key), DB2-Tabellen des Forever-Builds geladen.
- Kartengrafik aus dem lokalen Client (deutsch), Build-Skripte in werkzeuge/.
- Erste Version der Seite in docs/: Ingame-, Holz-, Pergament- und Nachtdesign; Ebenen, Allianz/Horde, Suche, Teilen-Link, Handyansicht.
- GitHub Pages eingeschaltet (frtgpo11.github.io/wow-map).
- Ahn'Qiraj als „noch nicht verfügbar“ markiert (im Client, nicht spielbar, ohne Termin).
- Ahn'Qiraj: Ruinen (20) und Tempel (40) mit Bosslisten aus dem Client (DungeonEncounter).
- Designs Holz/Pergament/Nacht scharf bis A0: 8-fache Auflösung als 8×8-Kacheln, nur sichtbare werden nachgeladen; eingebrannte (teils englische) Beschriftung der Zonenkarten per Retusche aus der Gravur entfernt (werkzeuge/text_retusche.py).
- Deutsche Namen statt englischer Client-Namen (Sturmwind, Eisenschmiede, Donnerfels, Unterstadt, Eschental, Winterquell, Mondlichtung, Düstermarschen, Vorgebirge des Hügellands, Süderstade, Schwarzfels …), Quelle warcraft.wiki.gg; Client-Namen bleiben suchbar.
- Eigene Markierungen: 6 Symbole, 6 Farben, Notiz; Speicher im Browser, Export/Import als Datei, Teilen-Link mit Markierungen.
- Druckfunktion: A4–A0, Ausschnitt, ganz Azeroth quer oder 2 Hochformatseiten zum Kleben; Fuß mit Gilde, Legende, Stand, Quellen.
