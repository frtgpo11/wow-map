# WoW Map – Projektstand

## Ziel & Warum
Interaktive Azeroth-Karte für „World of Warcraft: Forever“ für die Gilde „Overgeared and Underskilled“: online über GitHub Pages, lokal offline nutzbar, druckbar.

## Erfolgskriterien
- Alle Angaben Forever-korrekt und belegt, komplett deutsch.
- Filter blenden Inhalte sauber ein/aus; Druck zeigt genau die aktuelle Ansicht.
- Läuft auf PC und Handy.

## Rahmenbedingungen
- Datenquelle Nr. 1: wago.tools (DB2-CSV `wago.tools/db2/<Tabelle>/csv?build=1.60.1.71139&locale=deDE`, Dateien `wago.tools/api/casc/<FileDataID>?version=…`, BLP → PNG mit Pillow).
- Lokaler Ordner ist das Original, GitHub (frtgpo11/wow-map, öffentlich) die Kopie für die Gilde.
- Blizzard-Kartengrafik: interne Gildennutzung, nicht kommerziell (vom Nutzer so akzeptiert).
- Forever-Client: D:\Spiele\World of Warcraft\_forever_ (Produkt „wowf“, 1.60.1.71139).

## Beschlossene Entscheidungen (28.11.2026)
- Sprache: alles Deutsch. Namen immer deutsch (Sturmwind statt Stormwind), auch wenn der Forever-Client englische Namen nutzt; nur belegte Übersetzungen (daten/deutsche_namen.json).
- Fraktion: Standard Allianz, kleiner Umschalter auf Horde.
- Designs: (1) Ingame-Karte, (2) Holzkarte nach Fotos, (3) weitere Stile (Pergament, Nacht, Team-CI) – Nutzer streicht später.
- 30.11.2026: Eigene Designs entstehen aus echten Client-Geländedaten (Höhen, Wasser, Gebiets-IDs), nicht aus Kantenfiltern; Linien und Schrift scharf, Ziel Premium-Qualität bis A0 und tiefen Zoom. Fremde Kartengrafik (warcraftmaps.com, wowforevermap.com) nicht kopieren, nur eigener Stil.
- 30.11.2026: Auflösung „online gut, lokal maximal“ – Stufen 8/16 online, höhere nur lokal.
- Kopf: WoW-Forever-Logo + Gildenname in möglichst WoW-naher Schrift (noch kein Gildenwappen).
- Zoom: nahtlos, dazu wählbare Detailstufe (z. B. nur Zonenname + Stufenbereich).
- Inhalte: Zonen mit Stufen, Hauptstädte, Dungeons, Raids, Flugpunkte/-routen, Schiffe/Zeppeline, Portale (inkl. Himmelsgeborene), Gasthäuser, Mob-Level, Berufs-Rohstoffe. Keine Trainer.
- Suche mit Typfilter (NPC, Boss, Dungeon, Item/Drop). Items: Stoff-/Drop-Items → Gebiete/NPCs als Overlay; Sammel-Rohstoffe → Flächen-Overlay pro Zone; Boss-Drops → Fundort des NPCs.
- Druck: A4, A3, A1, A0; quer = beide Kontinente, hoch = je ein Kontinent (zum Zusammenkleben).
- Extras: eigene Markierungen (Browser-Speicher + Export/Import), Teilen-Link, Handyansicht.
- Tools zentral in C:\Daten\Projekte\Tools.

## Aktueller Fokus (30.11.2026)
- Ab jetzt ein Feature nach dem anderen, je Feature ein eigener Chat (Technik und Einstieg: TECHNIK.md).
- Nächster Schritt: ein einziges Design richtig gut machen – Optik, alle Symbole stimmen, Linienstärke aller Routen (Flug, Schiff, Zeppelin, Bahn, Portal) usw. Die übrigen Designs bleiben bis dahin unverändert.

## Aufgaben
- [x] Spieltabellen (DB2, deutsch, Build 1.60.1.71139) von wago.tools nach daten/roh/db2 geladen
- [x] Kartengrafik deutsch aus lokalem Client (eigener CASC-Leser), nahtlos: Azeroth → Kontinente → Zonen → Stadtpläne
- [x] GitHub verbunden (Deploy-Key), Push läuft
- [x] Daten: Zonen + Stufen, Hauptstädte, Orte, 34 Instanzen, Flugpunkte/-routen, Schiffe/Zeppeline/Bahn, Portal, Geistheiler
- [x] Seite: Zoom/Pan/Touch, Ebenen, Detailstufen, Allianz/Horde, 4 Designs (Ingame, Holz, Pergament, Nacht), Suche, Teilen-Link, Handyansicht
- [x] Druck: Dialog mit A4–A0, aktueller Ausschnitt / ganz Azeroth quer / 2 Seiten hochkant zum Kleben; Ausgabe über Druckfenster („Als PDF speichern“)
- [x] Eigene Markierungen: setzen (Knopf oder Rechtsklick), bearbeiten, verschieben, löschen; Browser-Speicher, Export/Import, im Teilen-Link und im Druck
- [ ] Gasthäuser recherchieren (nicht in Leatrix/Client-Tabellen)
- [ ] Berufe: Sammel-Rohstoffe als Flächen-Overlay je Zone; Stoff-/Drop-Suche (Gebiete/NPCs)
- [x] Holz-, Pergament-, Nachtdesign in 8-facher Auflösung (Kacheln, nachgeladen beim Zoomen/Drucken), eingebrannte Client-Beschriftung aus der Gravur entfernt
- [x] Design „Gemälde“ (30.11.2026): echtes Forever-Gelände aus den Minimap-Kacheln, gemaltes Meer, Mahlstrom-Wirbel, Relief – eigener Stil in Richtung warcraftmaps.com, keine fremde Grafik
- [x] Design „Holzkarte (Foto)“ nur lokal (30.11.2026): 7 Fotos ausgerichtet und gestapelt (Spiegelungen weg), entzerrt, per Ankerpunkten auf die Spielkarte verformt; Knopf erscheint nur, wenn die Bilder lokal vorhanden sind
- [x] Alle eigenen Designs neu und hochauflösend aus echten Geländedaten (30.11.2026); Holzkarte exakt mit deutscher Gravurschrift
- [ ] Ein Design fertigstellen (welches: offen) – Optik, Symbole, Routenstärken; danach die nächsten
- [ ] Optional: Stufe 32 lokal rendern (sehr tiefer Zoom); Ingame-Karte bleibt auf Blizzards Zonenbild-Auflösung begrenzt
- [ ] Beschriftungen, die sich überlappen, entzerren (z. B. Orgrimmar / Ragefireabgrund)
- [ ] Genaue Eingänge Tiefengrabhügel/Hyjalgipfel nach Öffnung am 09.12.2026

## Offene Fragen
- Welches Design wird als erstes fertiggestellt (Ingame, Holz, Pergament, Nacht, Gemälde)?
- Altes privates Design „Holzkarte (Foto)“ behalten oder entfernen, seit die Holzkarte exakt neu gebaut ist?
- Deutsche Namen kleinerer Orte ohne Beleg (z. B. Booty Bay, Everlook, Ratchet, Nighthaven, Aerie Peak, Stonard, Deathknell, Splintertreeposten) – bleiben vorerst wie im Client; Quelle für alte deutsche Ortsnamen gesucht.
- Ahn'Qiraj: Termin offen. Stand 28.11.2026 im Client, aber nicht spielbar; auf der Karte grau als „noch nicht verfügbar“. Bei Ankündigung freischalten.
- Insel Zephras liegt auf eigener Weltkarte; auf unserer Karte schematisch westlich von Lordaeron.
- Neue Forever-Karten laut UiMap: Hyjal (2482), Insel Zephras (2521, vermutl. Himmelsgeborene), Flusslande (2548), Shen'dralas (2652), Darkspear-Inseln (2524, Typ 6). Inhalte und Zugänge noch prüfen.
- Datenweg läuft ohne GUI: DB2 über wago.tools, Grafik/Gelände per eigenem CASC-Leser aus dem lokalen Client.

## Vorschläge (30.11.2026, nach Ansicht von warcraftmaps.com/worldmap und wowforevermap.com)
- Design „Gelände“: Draufsicht aus den Minimap-Kacheln des Forever-Clients (wie die Ansicht auf wowforevermap.com), scharf bis tief hinein.
- Funktionen: „Meine Stufe“ → passende Zonen hervorheben; Reiseplaner A→B (Flug, Boot, Zeppelin); Zonengrenzen ein/aus; Höhlen/Untergrund; Briefkästen; Sammelpunkte (Kräuter/Erz) als Flächen; Startdialog „Was willst du tun?“; Tastenkürzel-Legende.

## Zurückgestellt
- Reiseplaner A→B (nur falls wenig Aufwand).
