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
- Sprache: alles Deutsch.
- Fraktion: Standard Allianz, kleiner Umschalter auf Horde.
- Designs: (1) Ingame-Karte, (2) Holzkarte nach Fotos, (3) weitere Stile (Pergament, Nacht, Team-CI) – Nutzer streicht später.
- Kopf: WoW-Forever-Logo + Gildenname in möglichst WoW-naher Schrift (noch kein Gildenwappen).
- Zoom: nahtlos, dazu wählbare Detailstufe (z. B. nur Zonenname + Stufenbereich).
- Inhalte: Zonen mit Stufen, Hauptstädte, Dungeons, Raids, Flugpunkte/-routen, Schiffe/Zeppeline, Portale (inkl. Himmelsgeborene), Gasthäuser, Mob-Level, Berufs-Rohstoffe. Keine Trainer.
- Suche mit Typfilter (NPC, Boss, Dungeon, Item/Drop). Items: Stoff-/Drop-Items → Gebiete/NPCs als Overlay; Sammel-Rohstoffe → Flächen-Overlay pro Zone; Boss-Drops → Fundort des NPCs.
- Druck: A4, A3, A1, A0; quer = beide Kontinente, hoch = je ein Kontinent (zum Zusammenkleben).
- Extras: eigene Markierungen (Browser-Speicher + Export/Import), Teilen-Link, Handyansicht.
- Tools zentral in C:\Daten\Projekte\Tools.

## Aufgaben
- [x] Spieltabellen (DB2, deutsch, Build 1.60.1.71139) von wago.tools nach daten/roh/db2 geladen
- [ ] Kartengrafik (Weltkarten-Kacheln) per wago.tools-CASC laden und zusammensetzen; für tiefen Zoom ggf. Minimap-Kacheln über wow.export
- [ ] GitHub: Nutzer trägt Deploy-Key (~/.ssh/wow_map_deploy.pub) mit Schreibrecht in frtgpo11/wow-map ein, dann erster Push
- [ ] Forever-Daten recherchieren (Zonen, Instanzen, Flugpunkte, Verkehr, Portale, Gasthäuser, Rohstoffe)
- [ ] Grundgerüst der Seite (Karte, Filter, Designumschalter)
- [ ] Holzkarten-Design, weitere Designs
- [ ] Suche, Markierungen, Teilen-Link, Druck, Handyansicht

## Offene Fragen
- Neue Forever-Karten laut UiMap: Hyjal (2482), Insel Zephras (2521, vermutl. Himmelsgeborene), Flusslande (2548), Shen'dralas (2652), Darkspear-Inseln (2524, Typ 6). Inhalte und Zugänge noch prüfen.
- Computer-Use ist in dieser Sitzung nicht verfügbar; Datenweg läuft ohne GUI über wago.tools.

## Zurückgestellt
- Reiseplaner A→B (nur falls wenig Aufwand).
