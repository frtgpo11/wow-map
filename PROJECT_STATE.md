# WoW Map – Projektstand

## Ziel & Warum
Interaktive Azeroth-Karte für „World of Warcraft: Forever“ für die Gilde „Overgeared and Underskilled“: online über GitHub Pages, lokal offline nutzbar, druckbar.

## Erfolgskriterien
- Alle Angaben Forever-korrekt und belegt, komplett deutsch.
- Filter blenden Inhalte sauber ein/aus; Druck zeigt genau die aktuelle Ansicht.
- Läuft auf PC und Handy.
- Mitbewohner (01.12.2026): groß, scharf und hochwertig druckbar (Vektorgrafik gewünscht, gleichwertiger Weg genauso recht – spätestens beim A0-Schritt); am Ende Prüfung, dass nichts aus Classic/anderen Erweiterungen eingeflossen ist; „Style“.

## Rahmenbedingungen
- Datenquelle Nr. 1: wago.tools (DB2-CSV `wago.tools/db2/<Tabelle>/csv?build=1.60.1.71346&locale=deDE`, Dateien `wago.tools/api/casc/<FileDataID>?version=…`, BLP → PNG mit Pillow).
- Lokaler Ordner ist das Original, GitHub (frtgpo11/wow-map, öffentlich) die Kopie für die Gilde.
- Blizzard-Kartengrafik: interne Gildennutzung, nicht kommerziell (vom Nutzer so akzeptiert).
- Forever-Client: D:\Spiele\World of Warcraft\_forever_ (Produkt „wowf“, 1.60.1.71346).
- Lageprüfung: nach jedem neuen Client-Build oder Add-on-Update `python werkzeuge/pruefe_lage.py --build` (Bericht in `recherche/`, offene Punkte stehen oben).

## Beschlossene Entscheidungen (28.11.2026)
- Sprache: alles Deutsch. Namen seit 09.12.2026 wie im deutschen Forever-Client (siehe unten); bis dahin galt „immer deutsch (Sturmwind statt Stormwind)“.
- Fraktion: Standard Allianz, kleiner Umschalter auf Horde.
- Designs: (1) Ingame-Karte, (2) Holzkarte nach Fotos, (3) weitere Stile (Pergament, Nacht, Team-CI) – Nutzer streicht später.
- 30.11.2026: Eigene Designs entstehen aus echten Client-Geländedaten (Höhen, Wasser, Gebiets-IDs), nicht aus Kantenfiltern; Linien und Schrift scharf, Ziel Premium-Qualität bis A0 und tiefen Zoom. Fremde Kartengrafik (warcraftmaps.com, wowforevermap.com) nicht kopieren, nur eigener Stil.
- 30.11.2026: Auflösung „online gut, lokal maximal“ – Stufen 8/16 online, höhere nur lokal.
- 09.12.2026: Kleine Zonen wie Shen'dralas schon in der Übersicht beschriften; wird es dort zu voll, erst bei etwas höherem Zoom. Umgesetzt: Zonenname, sobald die Zone auf dem Bildschirm 45 px breit ist (vorher 90); bei Platzmangel haben größere Zonen Vorrang.
- 09.12.2026: Alle Namen wie im deutschen Forever-Client, auch die großen: Ironforge, Undercity, Thunder Bluff, Ashenvale, Winterspring, Moonglade, Southshore, Marschen von Dustwallow, Burg Shadowfang, Blackrocktiefen usw.; Flugpunkte wie am Flugmeister. Keine eigenen Eindeutschungen. Einzige Ausnahme: Sturmwind (so heißt die Stadt im Client; Weltkarte und Flugmeister schreiben dort Stormwind). Die alten deutschen Namen bleiben als Suchbegriffe (daten/deutsche_namen.json). Kleine Orte ohne alten deutschen Namen (Booty Bay, Ratchet, Everlook) werden nicht nachrecherchiert.
- 09.12.2026: Schiffs- und Zeppelinlinien zeigen die echten Routen statt Bögen: den Weg im Spiel und über das Meer die rote Linie des Ladebildschirms, beides aus dem Forever-Client. Je Verbindung wird ein Weg gezeichnet (Hin- und Rückweg weichen leicht ab).
- 09.12.2026: Meeresnamen wie im Client: „Das große Meer“, „Das verhüllte Meer“, „Das Verbotene Meer“, „Die südlichen Meere“ (Haupteinträge in AreaTable; ältere Unterbereiche schreiben „verbotene“ klein). Keine Schrift „Der Mahlstrom“: Der Client kennt ihn nur als Zeichnung auf seiner Weltkarte; der Wirbel bleibt.
- Kopf: WoW-Forever-Logo + Gildenname in möglichst WoW-naher Schrift (noch kein Gildenwappen).
- Zoom: nahtlos, dazu wählbare Detailstufe (z. B. nur Zonenname + Stufenbereich).
- Inhalte: Zonen mit Stufen, Hauptstädte, Dungeons, Raids, Flugpunkte/-routen, Schiffe/Zeppeline, Portale (inkl. Himmelsgeborene), Gasthäuser, Mob-Level. Keine Trainer. (Berufs-Rohstoffe am 01.12.2026 gestrichen)
- Suche mit Typfilter (NPC, Boss, Dungeon). Stoff-/Drop-Suche und Sammel-Rohstoff-Flächen am 01.12.2026 gestrichen („brauchen wir erstmal nicht“).
- Druck: A4, A3, A1, A0; quer = beide Kontinente, hoch = je ein Kontinent (zum Zusammenkleben).
- Extras: eigene Markierungen (Browser-Speicher + Export/Import), Teilen-Link, Handyansicht.
- Tools zentral in C:\Daten\Projekte\Tools.

## Beschlossen am 30.11.2026 (Grilling zum ersten fertigen Design)
- Hauptzweck: großes, „fulminantes“ Wandposter zum Ausdrucken; Bildschirm ist zweitrangig. Referenzformat A0 quer (ganz Azeroth), kleinere Formate werden davon skaliert.
- Es bleiben nur zwei Designs: **Gemälde** (jetzt) und **Holzkarte (Foto)** (später). Alle anderen (Ingame, Holz, Pergament, Nacht) und vorerst auch Holzkarte (Foto) werden ausgeblendet – Knöpfe und Karten. Renderer und Dateien bleiben, damit sie später wieder rein können.
- Linien, Symbole und Schrift hängen an der Karte (wachsen beim Zoomen mit, wie auf dem Poster), mit Untergrenze für die Übersicht und Obergrenze für tiefen Zoom.
- Symbole: Ingame-Symbole aus dem Forever-Client (Lücken aus Forever-Add-ons mit Quelle). Jedes Symbol steht immer mit Namen da. Dungeon und Raid klar unterscheidbar.
- Schrift: Original-WoW-Schrift (Friz Quadrata / Morpheus aus dem Client) nur lokal, gitignored; online freie Ersatzschrift. Auswahl über ein Musterblatt, das der Nutzer mit den Mitbewohnern ansieht. GitHub bleibt.
- Flugpunkte und Flugrouten sind getrennte Ebenen, in Fraktionsfarben (Allianz blau, Horde rot, neutral gelb).
- Routen dezent: Flugrouten dünn/halbtransparent, Schiff/Zeppelin/Bahn etwas kräftiger, immer unter Symbolen und Schrift; Linien setzen an Namen aus.
- Standardinhalt Poster – an: Zonennamen + Stufen, Hauptstädte, Dungeons/Raids, Allianz-Flugpunkte, Schiffe/Zeppeline/Bahn/Portale. Aus (zuschaltbar): Flugrouten, Geistheiler, kleine Orte, eigene Markierungen.
- Fraktion: Standard Allianz, Horde per Knopf; in Allianz-Ansicht Horde-Flugpunkte/-routen ganz ausgeblendet.
- Sichtbare Designfehler (überlappende Beschriftungen, Restfehler) werden in dieser Etappe behoben.
- Abnahme: Nutzer und Mitbewohner gemeinsam. Copyshop-Probedruck erst ganz am Ende als eigene Etappe, danach weiterer Feinschliff.

## Beschlossen am 13.12.2026
- Fehlendes ergänzt: 27 bekannte Orte, 7 Geistheiler laut Wowhead. Schlachtfelder kommen nicht auf die Karte (Nutzer). Burg Frostwolf und Dun Baldar fehlen (kein Gelände im Export).
- Holzkarte ist nicht mehr anwählbar (veraltete Gravuren); Dateien und Renderer bleiben.
- Zonenstufen ausgeblendet, solange sie nicht gegen Forever-Quellen geprüft sind (ersetzt am 17.12.2026 durch den Filter „Zonenlevel (Quests)“, siehe unten).

## Beschlossen am 17.12.2026
- Zonenstufen: Filter „Zonenlevel (Quests)“ (Standard an), einheitlich für alle Zonen aus den Questleveln des Add-ons NaowhForever_DiscoveryData (Quests.lua, Stand 15.12.2026). Regel in `werkzeuge/pruefe_questlevel.py`: von der niedrigsten Quest-Mindeststufe bis zum 90. Perzentil des Questlevels, Ausreißer weg. Anzeige als Orientierung, keine offizielle Empfehlung. Verworfen: Leatrix-Schätzungen, Wowhead-Gegnerstufen (zu uneinheitlich), Warcraft-Tavern-Tabelle (nur Stufe B), RestedXP (nur Stufe 1–22). Gebirgspass der Totenwinde ohne Stufe (keine Quests im Add-on).

## Nächste Etappe (Beschluss 01.12.2026)
- Gemälde-Poster sieht laut Nutzer gut aus; Rest dort nur Feinschliff.
- **Größte Priorität jetzt:** eine Karte genau im Stil der gekauften Holzkarte, aber für WoW Forever (gerade, maßstabsgetreu, Forever-Geografie, nur Forever-Kontinente). Ästhetik geht vor Routen/Icons; Icons sind erst einmal zweitrangig.
- Erkenntnis: Der letzte Versuch hat das Foto per Ankerpunkten (Thin-Plate-Spline, baue_holzfoto.py) auf die Forever-Geografie verformt. Weil die Holzkarte künstlerisch frei und für eine andere Erweiterung gezeichnet ist (andere Küsten, Proportionen, Northrend/Pandaria usw.), muss so eine Verformung Gravuren und Schrift verzerren.
- 01.12.2026: Nutzer hat die Musterkachel freigegeben → Renderer `werkzeuge/stil_holzkarte.py` (eigene Umsetzung, Fotos nur Stilvorlage). Erste Varianten (flach gemalt) vom Nutzer abgelehnt: Das Schwarz auf der Holzkarte ist Schatten der 3D-Struktur, nicht Farbe. Renderer daher als Höhenmodell aus Lagen umgebaut (Licht rechts oben, Schlagschatten, Spalten-Verschattung, Gebirge als Pyramiden-Stücke, Flüsse als Klüfte, Schlitze im Meer). Nutzer: „weiter so“. Danach ergänzt: Hochsee-Lagen über das ganze Meer (globaler Landabstand), kometenförmige Aussparungen entlang der Strömung, roter Mahlstrom als Spirale auf roter Grundplatte, Sumpf-Waben geglättet, längere Schatten. Stand: docs/muster/holzkarte_3d_detail.jpg und _gesamt.jpg (lokal, gitignored). Schrägfotos (01.12.2026, referenz/holzkarte/1796*.jpg) ausgewertet: Lagen ≈ 3 mm mit fast schwarzer, verkohlter Schnittkante; Gebirge tief und dicht graviert, dunkler; Wappen/Schilder aus 2–3 Lagen. Danach eingebaut (eigener Entwurf): Rahmen mit Flechtwerk-Ecken auf Unterplatte, Titelschild „AZEROTH“, Kompassrose (N/O/S/W), Wappenmedaillons Horde/Allianz (Gravur aus den Client-Wappen Interface\Timer\*-Logo), eingravierte Meeresnamen, dunklere Gebirge. Danach (Auftrag „alle Schritte bis nah ans Original“): Pyramiden in Originalgröße (≈ 5 Azeroth-Pixel, klar lesbare Dreiecke statt brauner Fläche), Gebirgsflecken entfernt, tiefere Meereslagen dunkler, Kontinent-Schilder (Kalimdor, Östliche Königreiche), Beschriftung eingraviert (CSS). Als Design „Holzkarte“ im Viewer wählbar (DESIGNS_AKTIV: gemaelde, holzkarte); Stufe 8 gerendert. Stufe 16 bewusst nicht (Nutzer 01.12.2026: Karte wird noch oft geändert, Hochauflösung erst am Ende). Geprüft: Übersicht, Zoom 4, Zoom 14 (0 Überlappungen), A0-Druck vollständig. Nutzer bietet an, Schrägfotos der Holzkarte nachzuliefern.
- Ansatz: die Karte im Holzstil neu aus den echten Forever-Geländedaten rendern – geschichtete Sperrholzlagen mit Schatten, blau gebeiztes Meer in Stufen, helles Birkenholz-Land, eingebrannte Berge/Wälder/Grenzen, Rahmen mit Knotenecken, Kompass, Titelschild, Wappen, roter Mahlstrom. Erst eine Musterkachel zur Auswahl, dann die ganze Karte.

## Übergabe für den nächsten Chat (01.12.2026)
- **Erledigt:** Gemälde Stufe 8 neu gerechnet (64/64 Kacheln, ohne Fehler), Zoom 4 gesichtet.
- **Nächster Schritt:** Abnahme Stufe 8 durch den Nutzer; noch prüfen: Zoom 14 und A0-Druckvorschau. Stufe 16 erst nach Abnahme.
- Falle Vorschau: Ein alter `http.server` aus einer früheren Sitzung kann Port 8765 belegen; dann weicht die Vorschau auf 8766 aus und der Tab bleibt leer. Alten Prozess beenden, Vorschau neu starten.
- Nutzer hat die Probe abgenommen („sieht schon recht gut aus“, Farben kräftig lassen). Technik dazu in TECHNIK.md, Abschnitt „Design Gemälde“.
- Holzkarte: pausiert, bleibt auf Stand 6846bc7 (nur Stufe 8).
- Gasthäuser: 58 Gastwirte als Ebene im Viewer (Commit 2c5cca1, eigene Sitzung).
- Arbeitsweise: sparsam rendern und Tokens sparen (TECHNIK.md „Arbeitsweise“).

## Stand 01.12.2026 (Nutzer)
- 01.12.2026: Holzkarten-Foto (privat, daten/privat/forever_karte): Englische Gravuren bleiben stehen, soweit sie zu Forever passen; Gravuren aus späteren Erweiterungen werden entfernt. Ergänzungen vorerst auch englisch. Umstellung auf Deutsch vielleicht später (Ausnahme von der Regel „alles Deutsch“, nur für dieses private Design).
- Holzkarte: Stopp, bleibt genau auf dem Stand von Commit 6846bc7.
- Jetzt wieder Gemälde verbessern. Gemeldete Fehler: harte, gerade Kanten/Rechtecke zwischen Gebieten (z. B. Brachland / Steinkrallengebirge / Eschental, Steinkrallengebirge unten links „eckig aneinandergeklatscht“); schwarze Punkte/Flächen (z. B. Brachland oben Mitte am Weg); Auflösung bei hohem Zoom (im Endprodukt). Vorgabe: tokensparend, erst Ästhetik, Hochauflösung zuletzt.
- Befund: Die Kanten stammen aus den Minimap-Kacheln des Clients (harte Texturwechsel an ADT-Kachel- und 33-m-Chunk-Grenzen), die Flecken aus eingebackenen dunklen Objekten/Schatten. Minimap hat ≈ 1 m je Pixel; Stufe 16 zeigt 2,8 m, Stufe 32 1,4 m je Pixel.
- Umsetzung in werkzeuge/stile.py (`minimap_bereinigt`, `gerade_kanten`): Minimap-Lücken gefüllt, dunkle Flecken entfernt, Grundfarbe als weicher Verlauf (Muster bleibt), auf Wunsch „kräftiger“: Pinselübergang im Band um Gebietsgrenzen und gerade Farbsprünge, Relief an geraden Felskanten weicher; Hauptstädte ausgenommen. Bisher nur zwei Probekacheln (docs/muster/gemaelde_naehte_vorher_nachher.jpg); Abnahme offen, danach Gemälde Stufe 8 neu.
- Danach auf Wunsch zusätzlich (Probe docs/muster/gemaelde_probe.jpg): Seen/Flüsse ohne Gischt mit dunklem Uferrand, Tiefe und Schimmer; Flachwasser im Meer aus der echten Wassertiefe; Gemälde-Charakter (dezente Wolkenschatten, Leinwand/Pinsel; Farben kräftig – „einheitliche Palette“ machte es blass und ist wieder raus); Wege leicht hervorgehoben. Schnee auf Gipfeln bewusst nicht (wäre Verfälschung, Nutzer 01.12.2026).
- Seite: Gildenname ohne „and“ („Overgeared Underskilled“); Stufenanzeige der Zonen einheitlich in der Farbe des Gebietsnamens (weiß; vorher grün, geändert 01.12.2026), Farblegende im Druck entfernt.
- Add-on OpenMap (D:\…\AddOns\OpenMap, MIT-Lizenz für den Code) geprüft: enthält Blizzards Weltkarten-Grafik in 256-px-Kacheln plus selbst gebaute Füll-/Küstenflächen für eine nahtlose Weltkarte – gröber als unsere Minimap-Grundlage, anderer (gezeichneter) Stil.

## Aktueller Fokus (30.11.2026)
- Ab jetzt ein Feature nach dem anderen, je Feature ein eigener Chat (Technik und Einstieg: TECHNIK.md).
- Etappe 1: Design **Gemälde** als A0-Poster fertig machen, Schritte (a)–(d) in dieser Reihenfolge, je Schritt Screenshots zur Ansicht.

### Abnahme-Checkliste Etappe 1 – Gemälde-Poster
**(a) Aufräumen**
- [x] Nur Gemälde ist wählbar (30.11.2026, `DESIGNS_AKTIV` in app.js); Knöpfe und Karten aller anderen Designs (inkl. Ingame und Holzkarte (Foto)) sind ausgeblendet, Dateien und Renderer bleiben erhalten.

**(b) Routen und Flugpunkte**
- [x] Flugpunkte und Flugrouten sind zwei getrennt schaltbare Ebenen.
- [x] Fraktionsfarben: Allianz blau, Horde rot, neutral gelb; Allianz-Ansicht zeigt keine Horde-Flugpunkte/-routen (Legende färbt mit).
- [x] Linienstärken folgen der Zoomregel (an der Karte, mit Unter- und Obergrenze) und sind auf A0 ausgelegt (A0: Schiff 1,3 mm, Bahn 1,4 mm, Portal 1,2 mm, Flug 0,7 mm).
- [x] Jede Routenart ist auch ohne Farbe am Strich erkennbar: Flug kurz gestrichelt, Schiff lang gestrichelt, Zeppelin Strich-Punkt, Bahn durchgezogen, Portal gepunktet.
- [x] Routen sind dezent, liegen unter Symbolen und Schrift und setzen an Namen aus (SVG-Maske, auch im Druck).
- Hinweis: Die Flugpunkt-Symbole selbst sind noch klein – Größe und Ingame-Optik folgen in (c).

**(c) Symbole und Schrift**
- [x] Musterblatt gezeigt (lokal docs/muster/), Auswahl 30.11.2026: Schrift 1 lokal (Morpheus + Friz Quadrata) / online Metamorphous + Marcellus; Flugpunkte 1 (Greif/Windreiter im Fraktionsring), Dungeons 1 (Dungeonbild als Medaillon), Raids 1 (größer, roter Ring + Schädel), Hauptstädte 1 (Portal-Symbol der Stadt), Reisen 2 (Portal mit Zielstadt-Bild).
- [x] Original-WoW-Schrift lokal (gitignored), Ersatzschrift online (Metamorphous, OFL, docs/schriften/), automatische Umschaltung.
- [x] Ingame-Symbole aus dem Forever-Client für Dungeon, Raid, Flugmeister, Schiff, Zeppelin, Bahn, Portal, Hauptstadt (alle aus dem Client, keine Add-ons nötig). Forever-eigene Instanzen ohne Client-Bild zeigen das allgemeine Dungeon-/Raidbild.
- [x] Jedes Symbol hat seinen Namen daneben (im Druck immer, am Bildschirm ab der jeweiligen Zoomstufe).
- [x] Symbole und Schrift folgen derselben Zoomregel wie die Linien (A0: Dungeon 12 mm, Raid 15 mm, Flugpunkt 9 mm, Zonenname 7 mm).

**(d) Beschriftung und Restfehler**
- [x] Keine überlappenden Beschriftungen in Übersicht, Zoom 4, Zoom 14 und A0-Druckvorschau (01.12.2026, gemessen: 0 Überlappungen). Symbole ohne Platz rücken mit Führungslinie zur Seite; im A0-Druck fällt kein Symbol und kein Name weg.
- [x] Kerbe/Wasserfläche im Südwesten Kalimdors behoben (Gelände um Ahn'Qiraj ohne Gebiets-ID zählt jetzt als Land).
- [x] Strich im Meer östlich von Winterquell behoben (flaches Platzhalter-Gelände auf 0 m vor Azshara gilt als Meer).
- [x] Standardinhalt wie beschlossen (an: Zonen + Stufen, Hauptstädte, Dungeons/Raids, Allianz-Flugpunkte, Schiff/Zeppelin/Bahn/Portal; aus: Flugrouten, Geistheiler, kleine Orte, eigene Markierungen).

**Abnahme**
- [x] Selbst geprüft: Übersicht, Zoom 4, Zoom 14, A0-Druckvorschau (01.12.2026, je 0 Überlappungen; A0 ohne fehlende Symbole/Namen).
- [ ] Nutzer und Mitbewohner haben am Bildschirm und in der A0-Druckvorschau abgenommen. – Nutzer: „sieht gut aus“ (01.12.2026); Mitbewohner noch offen.

## Aufgaben
- [x] **Prio (Nutzer 01.12.2026): Daten auf Forever-Stand korrigieren.** Umgesetzt 01.12.2026 (Raids, Dungeonstufen; siehe CHANGELOG). Flugpunkt Hafen von Powderfuse bleibt weg (im Client zwei vorbereitete Einträge ohne Flugrouten und ohne Fraktionsbit, Prüfung 07.12.2026; bei Client-Updates erneut prüfen). Optik ist abgenommen („äußerst gut“), jetzt nur noch Richtigkeit der Daten. Prüfbericht: `recherche/datenpruefung_2026-12-01.md`. Befund: Gebiete vollständig (44, inkl. Flusslande, Shen'dralas, Hyjal, Zephras); Fehler bei den Raids (Zul'Gurub, Geschmolzener Kern, Pechschwingenhort, Ahn'Qiraj nicht in Forever; Onyxia ohne „ab 09.12.“) und bei mehreren Dungeonstufen. Umsetzung wartet auf Freigabe des Nutzers.
- [x] Externe Prüfrunde (07.12.2026): vier KI-Berichte (ChatGPT, Gemini, Perplexity, Claude) gegen Forever-Daten geprüft, Bericht `recherche/datenpruefung_2026-12-07.md`. Umgesetzt: Orte der neuen Zonen (Flusslande, Hyjal, Insel Zephras) und Hafen von Sturmwind, Zephras-Zonenname mit „eigene Karte · Lage schematisch“, „Die Südlichen Meere“, Himmelsschneider statt Boot/Zeppelin nach Zephras, Grammatik der Reisenamen, Raid-Hinweise (Hyjal, Die Flüsternde Schlucht), Gasthaus-Orte. Zonenstufen bewusst ausgeklammert (Nutzer: im Netz widersprüchlich). Widerlegt: Shen'dralas fehlt, Cataclysm-Kartenbasis.
- [ ] Holzkarten-Foto auf Forever-Stand (privat): Nicht-Forever-Gebiete und -Gravuren entfernt, Shen'dralas/Riverglades/Dalaran graviert (v35, Dunst gemindert); offen: Insel Zephras als eigener Schritt (eigene Karte 2991, Platz auf der Holzkarte frei wählen), Übergang Land/Meer östlich des Sumpflands (ehem. Schattenhochland) und Fleck östlich von Thelsamar noch unsauber, Gravur „Verdant …“ südwestlich vom Mahlstrom ungeklärt; vor der Beschriftung (echter Text, alte Gravuren entfernen?) beim Nutzer melden. Ort der Insel Zephras noch aus Client-Daten bestimmen.
- [x] Spieltabellen (DB2, deutsch, Build 1.60.1.71139) von wago.tools nach daten/roh/db2 geladen
- [x] Kartengrafik deutsch aus lokalem Client (eigener CASC-Leser), nahtlos: Azeroth → Kontinente → Zonen → Stadtpläne
- [x] GitHub verbunden (Deploy-Key), Push läuft
- [x] Daten: Zonen + Stufen, Hauptstädte, Orte, 34 Instanzen, Flugpunkte/-routen, Schiffe/Zeppeline/Bahn, Portal, Geistheiler
- [x] Seite: Zoom/Pan/Touch, Ebenen, Detailstufen, Allianz/Horde, 4 Designs (Ingame, Holz, Pergament, Nacht), Suche, Teilen-Link, Handyansicht
- [x] Druck: Dialog mit A4–A0, aktueller Ausschnitt / ganz Azeroth quer / 2 Seiten hochkant zum Kleben; Ausgabe über Druckfenster („Als PDF speichern“)
- [x] Eigene Markierungen: setzen (Knopf oder Rechtsklick), bearbeiten, verschieben, löschen; Browser-Speicher, Export/Import, im Teilen-Link und im Druck
- [x] Gasthäuser (01.12.2026): 54 Gasthäuser der offenen Welt auf der Karte (22 Allianz, 22 Horde, 10 neutral), Daten in daten/ergaenzungen.json (`gasthaeuser`), Quelle Add-on NaowhForever 1.6.1 + Wowhead Forever (Gastwirt-Filter, 61 NPCs). Forever-neu laut Wowhead: Hyjal (3), Flusslande (3), Insel Zephras (2), Shen'dralas, Azshara (Talrendisspitze).
- [x] Ebene „Gasthäuser“ im Viewer (01.12.2026): Ruhestein-Symbol aus dem Client im Fraktionsring, Standard aus, ab Zoom 1,7, Namen ab Zoom 5 (Ort, in Hauptstädten der Gastwirt); Infotafel mit Gastwirt und Quelle; suchbar.
- [x] Unsichere Fälle geprüft (01.12.2026, Subagenten): Barackenmeister Harlan bestätigt (Titel Gastwirt, nur Allianz). Nicht auf der Karte (`nicht_auf_karte` mit Grund): Amisi Azurblick u. a. (nur in der Instanz Dalaran), Kurll (Händler für Essen & Trinken), Agriel Firebrew (Kneipe „The Drunken Dwarf“, kein Gastwirt), Jessica Chambers (laut Wowhead-Kommentar in Forever noch keine Gastwirtin).
- [x] Holz-, Pergament-, Nachtdesign in 8-facher Auflösung (Kacheln, nachgeladen beim Zoomen/Drucken), eingebrannte Client-Beschriftung aus der Gravur entfernt
- [x] Design „Gemälde“ (30.11.2026): echtes Forever-Gelände aus den Minimap-Kacheln, gemaltes Meer, Mahlstrom-Wirbel, Relief – eigener Stil in Richtung warcraftmaps.com, keine fremde Grafik
- [x] Design „Holzkarte (Foto)“ nur lokal (30.11.2026): 7 Fotos ausgerichtet und gestapelt (Spiegelungen weg), entzerrt, per Ankerpunkten auf die Spielkarte verformt; Knopf erscheint nur, wenn die Bilder lokal vorhanden sind
- [x] Alle eigenen Designs neu und hochauflösend aus echten Geländedaten (30.11.2026); Holzkarte exakt mit deutscher Gravurschrift
- [ ] Etappe 1: Gemälde als A0-Poster fertigstellen (Checkliste oben)
- [ ] Holzkarte Stufe 16 rendern (für scharfen A0-Druck) – auf Wunsch des Nutzers verschoben (01.12.2026). Aufruf: `PROZESSE=4 python werkzeuge/stile.py holzkarte 16` (mit 12 Prozessen reicht der Speicher nicht), dauert über eine Stunde.
- [ ] Holzkarte beim nächsten Neurendern: Meeresnamen wie im Client und ohne „Der Mahlstrom“ (Quelltext stil_holzkarte.py geändert 07.12. und 09.12.2026; Raster Stand 6846bc7 zeigt noch „Das Große Meer“, „Das Verhüllte Meer“, „Die Südsee“ und „Der Mahlstrom“).
- [ ] Knopf „beide Fraktionen“ zugleich anzeigen – umsetzen, wenn einfach (Nutzer 01.12.2026)
- [ ] Vor dem Druck: Forever-Prüfung aller Inhalte (nichts aus Classic/anderen Erweiterungen) – Wunsch der Mitbewohner
- [ ] Copyshop-Probedruck A0 (wichtig), danach Feinschliff
- [ ] Später: Holzkarte (Foto) gerade ziehen, Elemente der Holzkarte erkennen und als wiederverwendbare Bausteine speichern, damit auf die korrekte Forever-Geografie umbauen (nicht zu Forever gehörende Kontinente entfernen)
- [ ] Langfristig: zoombares Design „Weltkarte“, z. B. aus den Bildern des Add-ons OpenMap
- [ ] Langfristig: ausgeblendete Designs ggf. wieder einbauen und verbessern
- [ ] Optional: Stufe 32 lokal rendern (sehr tiefer Zoom); Ingame-Karte bleibt auf Blizzards Zonenbild-Auflösung begrenzt
- [x] Beschriftungen, die sich überlappen, entzerren (01.12.2026, für Gemälde)
- [x] Eingänge der neuen Raids (09.12.2026): Die Tiefengrabhügel Hyjal 70,0 / 62,0 (Wowhead-Leitfaden und NaowhForever einig), Hyjalgipfel Hyjal 89,0 / 32,0 (Wowhead). Namen im Client-Build 71346 bestätigt (Map 3052 „Die Tiefengrabhügel“, 2981 „Hyjalgipfel“).
- [x] Lageprüfung aller Kartenpunkte mit Prüfskript `werkzeuge/pruefe_lage.py` (09.12.2026, Bericht `recherche/lagepruefung_2026-12-09.md`).
- [ ] Port-Punkte aus dem Add-on Magic Paths als eigene Ebene der Karte (PROJ-17). Spezifikation und Bau im Magic-Paths-Projekt (`C:\Daten\KI-System\ki-system\software\magic-paths-addon`), Beschluss dort 09.12.2026: Seite bleibt öffentlich; Olaf aktualisiert aus seiner SavedVariables-Datei per wiederkehrender Claude-Code-Aufgabe. Zuständig: Magic-Paths-Sitzung; Frist: offen. Für die Karte gilt: Punkte haben `karte` (UiMap) und `x`, `y` (0–1) wie im Spiel → `zone_zu_az(karte, x*100, y*100)`; die Aktualisierung committet nur ihre eigene Datendatei; vorher CLAUDE.md und TECHNIK.md dieses Projekts lesen.

## Offene Fragen
- **Inseln (13.12.2026, grober Fehler):** Die Weltkarte im Forever-Client (neu gezeichnet) zeigt eine Inselgruppe oben in der Mitte und zwei Inseln südlich beiderseits des Mahlstroms. Unsere Karte hat diese nicht, und Zephras ist frei („schematisch“) gesetzt. Nötig: im Spiel auf der Azeroth-Weltkarte nachsehen, welche Insel welche ist; dann Zephras versetzen und Gemälde neu rendern. Zuständig für das Nachsehen: Nutzer.
- Ahn'Qiraj: Termin offen. Stand 28.11.2026 im Client, aber nicht spielbar; auf der Karte grau als „noch nicht verfügbar“. Bei Ankündigung freischalten.
- Insel Zephras liegt auf eigener Weltkarte; auf unserer Karte schematisch westlich von Lordaeron. Seit 07.12.2026 am Zonennamen gekennzeichnet („eigene Karte · Lage schematisch“).
- Hafen von Sturmwind (07.12.2026): Der Ortsname liegt im Stadtgebiet und wird in jeder Zoomstufe vom Sturmwind-Symbol verdeckt (per Suche erreichbar). Ortsnamen ausweichen lassen oder kleineres Stadtsymbol im tiefen Zoom?
- Insel Zephras und Schiffsrouten (09.12.2026): Die drei Nordrouten ab Auberdine (nach Southshore, Menethil, Sturmwind) streifen laut Ladebildschirm die Südspitze unserer schematisch gesetzten Insel Zephras. So lassen oder die Insel verschieben? Verschieben heißt, das Gemälde neu zu rendern.
- Die Tiefengrabhügel (09.12.2026): drei Eingänge (Hyjal, Winterspring, Schwarzschlundfeste). Die Karte zeigt nur Hyjal, die beiden anderen stehen im Infotext (Wowhead nennt keine Koordinaten). Eigene Symbole, sobald die Lage belegt ist?
- Gilneas: im Forever-Gelände vorhanden, absichtlich nicht gezeichnet (nicht spielbar), wie GM-Insel und Gillijim.
- Neue Forever-Karten laut UiMap: Hyjal (2482), Insel Zephras (2521, vermutl. Himmelsgeborene), Flusslande (2548), Shen'dralas (2652), Darkspear-Inseln (2524, Typ 6). Inhalte und Zugänge noch prüfen.
- Datenweg läuft ohne GUI: DB2 über wago.tools, Grafik/Gelände per eigenem CASC-Leser aus dem lokalen Client.

## Vorschläge (30.11.2026, nach Ansicht von warcraftmaps.com/worldmap und wowforevermap.com)
- Design „Gelände“: Draufsicht aus den Minimap-Kacheln des Forever-Clients (wie die Ansicht auf wowforevermap.com), scharf bis tief hinein.
- Funktionen: „Meine Stufe“ → passende Zonen hervorheben; Reiseplaner A→B (Flug, Boot, Zeppelin); Zonengrenzen ein/aus; Höhlen/Untergrund; Briefkästen; Sammelpunkte (Kräuter/Erz) als Flächen; Startdialog „Was willst du tun?“; Tastenkürzel-Legende.
- 09.12.2026: Mess-Add-on für eine Lage „wie im Spiel gemessen“: zeichnet beim Spielen die genaue Position auf (Geistheiler, Gastwirte, Flugmeister, Instanz-Eingänge); `pruefe_lage.py` liest es als stärkste Quelle. Nur so lassen sich Punkte prüfen, die nicht in den Client-Dateien stehen. **Umgesetzt 09.12.2026:** `werkzeuge/addon/WoWMapMessung`, Auswertung in `pruefe_lage.py` (TECHNIK.md, Abschnitt „Lageprüfung“). Test im Spiel durch den Nutzer steht aus.

## Zurückgestellt
- 13.12.2026: Nachmessen der unbestätigten Punkte im Spiel (auch mit dem Mess-Add-on) wird nicht gemacht (Nutzer). Kein Stand-/Spielstand-Hinweis zusätzlich auf der Karte (Nutzer).
- Reiseplaner A→B (nur falls wenig Aufwand).
