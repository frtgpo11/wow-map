# Azeroth-Karte für WoW Forever · Gilde „Overgeared and Underskilled“

Interaktive Karte nur mit Daten aus **World of Warcraft: Forever** (Build 1.60.1.71139), komplett deutsch.
Online über GitHub Pages, offline per Doppelklick auf `docs/index.html`.

## Bedienung
- Mausrad / Ziehen / Doppelklick, am Handy Zwei-Finger-Zoom. ⌂ zeigt ganz Azeroth.
- Oben rechts Allianz/Horde (Standard: Allianz). Links Designs, Detailstufen, Ebenen und Suche.
- „Link zu dieser Ansicht kopieren“ teilt Ausschnitt, Design, Fraktion und Ebenen.

## Datenquellen
| Was | Woher |
|---|---|
| Kartengrafik, Zonen, Orte, Flugrouten | lokaler Forever-Client (CASC, deDE) + Spieltabellen von wago.tools (gleicher Build) |
| Stufen, Instanzen, Flugpunkte, Schiffe/Zeppeline/Portale, Geistheiler | Add-on Leatrix Maps 1.60.35 (Forever) – nur Fakten übernommen |
| Neue Raids, Hinweise zu neuen Dungeons | Dungeon- & Raid-Atlas des Teams; Pflege in `daten/ergaenzungen.json` |

## Neu bauen
Benötigt Python mit Pillow und numpy sowie den Forever-Client unter `D:\Spiele\World of Warcraft`.
```
python werkzeuge/hole_kacheln.py      # Kartenkacheln aus dem Client (deutsch)
python werkzeuge/baue_karten.py       # Ingame-Karten + docs/daten/karten.js
python werkzeuge/lies_leatrix.py      # Fakten aus Leatrix Maps
python werkzeuge/baue_daten.py        # docs/daten/orte.js
python werkzeuge/hole_minimap.py      # Gelände-Draufsicht (Minimap-Kacheln) aus dem Client
python werkzeuge/hole_hoehen.py       # Höhen, Wasserpegel (MH2O) und Gebiets-IDs aus den ADT-Dateien
python werkzeuge/stile.py holz,pergament,nacht,gemaelde 8    # eigene Designs, Stufe 8 (online)
python werkzeuge/stile.py holz,pergament,nacht,gemaelde 16   # Stufe 16 (online)
python werkzeuge/stile.py holz 32                           # optional, nur lokal (docs/daten/hd.js, gitignored)
```
Lokal testen: `python -m http.server 8765 --directory docs`. Technik und Aufbau: [TECHNIK.md](TECHNIK.md).

Alle Spielgrafiken © Blizzard Entertainment – nichtkommerzielle Fan-Karte für die Gilde.

## Drucken
Seitenleiste → „Drucken / Poster als PDF“: Format A4–A0 und Inhalt wählen (aktueller Ausschnitt, ganz Azeroth quer, oder zwei Hochformatseiten Kalimdor/Östliche Königreiche im selben Maßstab zum Zusammenkleben). Im Druckfenster „Als PDF speichern“, Ränder „Keine“, Hintergrundgrafiken an. Gedruckt werden Design, Fraktion und Ebenen wie auf dem Bildschirm; Symbole wachsen mit dem Format.

## Eigene Markierungen
„Markierung setzen“ in der Seitenleiste, dann auf die Karte tippen – am PC geht auch Rechtsklick. Gespeichert wird nur im Browser (localStorage, Schlüssel `wowmap.markierungen.v1`), getrennt je Browser, Gerät und für Online-Seite bzw. lokale Datei. Löschen der Browserdaten oder ein privates Fenster löscht sie. Sichern/weitergeben per „Exportieren“ (JSON-Datei) und „Importieren“; der Teilen-Link nimmt sie mit (Parameter `m`), der Empfänger kann sie übernehmen.

## Deutsche Namen
Der deutsche Forever-Client nutzt für viele Orte englische Namen. `werkzeuge/baue_daten.py` ersetzt sie nach `daten/deutsche_namen.json` (nur belegte Übersetzungen); der Client-Name bleibt in `name_client` und ist suchbar.

## Holzkarte (Foto) – nur privat
Foto der gekauften Holzkarte, nur für den eigenen Rechner (nicht veröffentlichen). Bau: `python werkzeuge/baue_holzfoto_stapel.py` (Fotos ausrichten, stapeln, entzerren → `daten/privat/holzfoto_gerade.jpg`), dann `python werkzeuge/baue_holzfoto.py`. Die Ausgabe liegt in `docs/karten/design_holzfoto*` und ist per `.gitignore` ausgeschlossen; der Knopf „Holzkarte (Foto)“ erscheint nur, wenn diese Dateien da sind. Zum Öffnen `docs\index.html` lokal starten.
