# Changelog

## 30.11.2026
- Privates Design „Holzkarte (Foto)“ aus den eigenen Fotos (werkzeuge/baue_holzfoto_stapel.py, baue_holzfoto.py); Bilder nur lokal, nicht im Repository.
- Neues Design „Gemälde“: Gelände aus den Minimap-Kacheln des Forever-Clients (werkzeuge/hole_minimap.py, baue_gelaende.py), malerisch bearbeitet mit dunklem Meer, Flachwasser, Gischt und Mahlstrom (baue_gemaelde.py); 8-fache Auflösung als Kacheln.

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
