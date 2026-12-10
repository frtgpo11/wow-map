# Arbeitsregeln für dieses Projekt

Ich erzähle dir ungeordnet von diesem Projekt. Ordne neue Informationen
selbstständig ein in: Ziel & Warum, Erfolgskriterien, Rahmenbedingungen,
beschlossene Entscheidungen, Aufgaben (mit Zuständig/Frist, falls genannt),
offene Fragen, Vorschläge, Zurückgestellt.

- Pflege PROJECT_STATE.md direkt. Erledigtes kommt mit Datum in CHANGELOG.md.
- Erfinde keine Beschlüsse, Zuständigkeiten oder Termine.
- Frage nur bei wesentlichen Unklarheiten nach.
- Bewahre weiterhin gültige Informationen.
- Bestätige nach Änderungen kurz, was tatsächlich gespeichert wurde.
- Bei „was steht an?“: offene Aufgaben nach Dringlichkeit, Fristen zuerst,
  und weise auf Aufgaben ohne Zuständige hin.
- Wenn Ziel oder Erfolgskriterien fehlen, frag einmal danach.
- Ausnahme zur Vorlage: Dieses Projekt wird nach GitHub gepusht (frtgpo11/wow-map, GitHub Pages).

- Technik, Aufbau, Bauschritte und bekannte Fallen stehen in `TECHNIK.md` – vor Arbeiten an Seite oder Designs lesen.
- Ein Feature nach dem anderen; jede Änderung vor Abgabe selbst im Browser prüfen (Übersicht, Zoom 4, Zoom 14, Druckvorschau).
- Nach jeder Datenänderung (baue_daten.py, ergaenzungen.json, neuer Client-Build, Add-on-Update) `python werkzeuge/pruefe_lage.py --build` laufen lassen und neue Abweichungen unter „Offen“ klären, bevor gepusht wird.

## Fachregeln
- Nur Daten aus „World of Warcraft: Forever“. Nichts aus Classic/Retail ungeprüft übernehmen; jede Angabe braucht eine Forever-Quelle (Client-Export, Wowhead /forever, AllTheThings forever-DB, Forever-Add-on-Daten).
- Recherchen (Spielfakten, Namen, Koordinaten, Prüfberichte anderer KIs) nach der Belegpflicht in `~/.claude/skills/wow-forever-recherche/belege.md`: Quelle mit `hole_seite.py` speichern, wörtliches Zitat, Prüfung mit `pruefe_belege.py`. Modellwissen ist keine Quelle. Daten aus Client-Export und Add-ons bleiben hier die erste Quelle (Stufe A).
- Alles auf Deutsch. Namen wie im deutschen Forever-Client, auch wenn er englische Namen nutzt (Ironforge, Undercity, Booty Bay); keine eigenen Eindeutschungen (Beschluss 09.12.2026). Einzige Ausnahme: Sturmwind. Gepflegt in `daten/deutsche_namen.json`; alte deutsche Namen (Eisenschmiede …) bleiben nur Suchbegriffe.
- Standard-Ansicht ist immer Allianz.
- Fotos in `referenz/holzkarte/` zeigen die gekaufte Holzkarte (fremdes Kunstwerk). Für die öffentliche Seite nur Stilvorlage. Privat (nur lokal, für die Mitbewohner) darf daraus das Design „Holzkarte (Foto)“ gebaut werden – Bilder liegen in `daten/privat/` und `docs/karten/design_holzfoto*`, alles in `.gitignore`, nie pushen oder weitergeben.
- Tools: wow.export liegt in `C:\Daten\Projekte\Tools\wow.export`.
