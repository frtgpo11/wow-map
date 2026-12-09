# Lageprüfung der Karte (09.12.2026)

Erzeugt von `werkzeuge/pruefe_lage.py`. Daten aus Client-Build 1.60.1.71346. Auf wago.tools ist kein neuerer Build. Abstände in Metern (= Yards im Spiel).

| Ebene | geprüft gegen | Punkte | stimmen | Bemerkung |
| --- | --- | ---: | ---: | --- |
| Im Spiel gemessen | Add-on WoWMapMessung | 0 | 0 | noch keine Messungen (WoWMapMessung.lua in WTF\Account\*\SavedVariables fehlt) |
| Flugpunkte | Client (TaxiNodes) | 65 | 65 | Median 1 m, höchstens 4 m |
| Dungeons/Raids | Client (Map.Corpse) | 22 | 21 | Schwelle 350 m |
| Dungeons/Raids | Add-on NaowhForever | 32 | 29 | Schwelle 150 m |
| Geistheiler | Wowhead Forever (Stand 09.12.2026) | 103 | 103 | Median 3 m; 7 Wowhead-Punkte fehlen auf der Karte |
| Gasthäuser | Client (Rastgebiet-Auslöser) | 54 | 40 | 4 in Hauptstädten (ganze Stadt ist Rastgebiet), 10 neu in Forever ohne Auslöser im Client: nur Add-on und Wowhead |
| Ergänzte Orte | Client (Gelände-Gebiet) | 8 | 6 | 1 knapp daneben (Hafen von Stormwind); ohne Gelände im Export: Shen'dar, Valanaar |

## Offen

- keine neuen Abweichungen

## Im Spiel nachsehen

- Lage ungefähr markiert: Hyjalgipfel
- Insel Zephras: eigene Weltkarte, auf Azeroth nur schematisch eingesetzt
- Geistheiler aus der Tabelle unten (nur Wowhead)
- Gasthäuser, die nur eine Quelle kennt: Sebelia (Hyjal), Ortak Lomgok (Hyjal), Caitir Flinthew (Hyjal), Berdun Cliffbrew (Azshara), Adarien (Shen'dralas), Donaal Downbreeze (Insel Zephras)
- Messen beim Spielen: Add-on `werkzeuge/addon/WoWMapMessung` (TECHNIK.md, Abschnitt „Lageprüfung“)

## Dungeons und Raids gegen den Client

Vergleichspunkt ist der Punkt, an dem man nach einem Tod in der Instanz vor dem Eingang steht (Map.Corpse). Er liegt meist am Eingang, bei Höhlen und Bergen auch etwas davor. Neue Forever-Instanzen haben im Client keinen solchen Punkt.

| Instanz | Abstand | Ergebnis | Gebiet am Punkt (Client) |
| --- | ---: | --- | --- |
| Burg Shadowfang | 3 m | stimmt | Burg Shadowfang |
| Das Verlies | 57 m | stimmt | Sturmwind |
| Die Todesminen | 204 m | stimmt | Moonbrook |
| Die Höhlen des Wehklagens | 195 m | stimmt | Die Blühende Oase |
| Kral von Razorfen | 0 m | stimmt | Der Kral von Razorfen |
| Blackfathom-Tiefe | 168 m | stimmt | Der Zoramstrand |
| Uldaman | 236 m | stimmt | Terrasse des Schöpfers |
| Gnomeregan | 327 m | stimmt | Gnomeregan |
| Versunkener Tempel | 320 m | stimmt | Tränenteich |
| Hügel von Razorfen | 0 m | stimmt | Die Hügel von Razorfen |
| Das Scharlachrote Kloster | 134 m | stimmt | Flüstergärten |
| Zul'Farrak | 5 m | stimmt | Zul'Farrak |
| Der Blackrock | 204 m | stimmt | Der Blackrock |
| Blackrocktiefen | 257 m | stimmt | Der Blackrock |
| Onyxias Hort | 36 m | stimmt | Der Drachensumpf |
| Scholomance | 29 m | stimmt | Caer Darrow |
| Stratholme | 81 m | stimmt | Stratholme |
| Maraudon | 11 m | stimmt | Das Tal der Speere |
| Ragefireabgrund | 5 m | stimmt | Orgrimmar |
| Düsterbruch (Ost) | 238 m | stimmt | Feralas |
| Düsterbruch (West) | 186 m | stimmt | Feralas |
| Düsterbruch (Nord) | 388 m | bekannt | Feralas |

## Dungeons und Raids gegen das Add-on NaowhForever 1.8.2

Bei mehreren Eingängen zu einem Kartensymbol zählt der nächste.

| Instanz | Add-on (Zone, x / y) | Abstand | Ergebnis | Gebiet am Punkt (Client) |
| --- | --- | ---: | --- | --- |
| Ausgrabungsstätte: Sumpfland | Sumpfland 53,4 / 65,3 | 342 m | bekannt: NaowhForever liegt bei den Thelgenfelsen; unser Punkt (Leatrix) liegt im Client-Gebiet „Ausgrabungsstätte: Sumpfland“. | Ausgrabungsstätte: Sumpfland |
| Blackfathom-Tiefe | Ashenvale 13,9 / 14,3 | 35 m | stimmt | Der Zoramstrand |
| Burg Shadowfang | Silberwald 45,5 / 67,7 | 30 m | stimmt | Burg Shadowfang |
| Dalaran | Alteracgebirge 21,7 / 68,3 | 407 m | bekannt: NaowhForever setzt den Eingang mitten in die Stadt. Der Wowhead-Leitfaden (Alteracgebirge 8,0 / 61,2), Leatrix und der Team-Atlas liegen auf unserem Punkt am Lordameresee (Kanalisation). | Silberwald |
| Das Scharlachrote Kloster | Tirisfal 83,9 / 31,6 | 89 m | stimmt | Flüstergärten |
| Das Verlies | Stormwind 51,0 / 68,1 | 33 m | stimmt | Sturmwind |
| Der Blackrock | Sengende Schlucht 41,1 / 95,3 | 205 m | bekannt: Ein Symbol für den ganzen Berg; NaowhForever führt die Eingänge im Berg einzeln. | Der Blackrock |
| Die Halle der Thanen | Ironforge 43,0 / 51,0 | 122 m | stimmt | Dun Morogh |
| Die Höhlen des Wehklagens | Das Brachland 46,0 / 36,3 | 7 m | stimmt | Die Blühende Oase |
| Die Ruinen von Lordaeron | Undercity 71,6 / 11,4 | 8 m | stimmt | Ruinen von Lordaeron |
| Die Schwarzschlundfeste | Azshara 38,6 / 33,2 | 0 m | stimmt | Schwarzschlundfeste |
| Die Tiefengrabhügel | Hyjal 70,1 / 62,0 | 4 m | stimmt | Hyjal |
| Die Todesminen | Westfall 43,2 / 72,4 | 29 m | stimmt | Moonbrook |
| Die Versunkene Stadt | Schlingendorntal 21,4 / 27,9 | 7 m | stimmt | Das Finstere Riff |
| Düsterbruch (Nord) | Feralas 62,9 / 24,9 | 28 m | stimmt | Feralas |
| Düsterbruch (Ost) | Feralas 64,9 / 29,4 | 38 m | stimmt | Feralas |
| Düsterbruch (West) | Feralas 60,3 / 30,7 | 23 m | stimmt | Feralas |
| Feste Krol'dok | Flusslande 37,5 / 37,3 | 0 m | stimmt | Feste Krol'dok |
| Gefängnis von Alcaz | Marschen von Dustwallow 75,3 / 14,1 | 0 m | stimmt | Insel Alcaz |
| Gnomeregan | Dun Morogh 24,0 / 40,0 | 16 m | stimmt | Gnomeregan |
| Hyjalgipfel | Hyjal 85,3 / 33,0 | 130 m | stimmt | Hyjal |
| Hügel von Razorfen | Das Brachland 50,9 / 92,9 | 1 m | stimmt | Die Hügel von Razorfen |
| Kral von Razorfen | Das Brachland 42,2 / 89,8 | 8 m | stimmt | Der Kral von Razorfen |
| Maraudon | Desolace 30,1 / 61,9 | 49 m | stimmt | Das Tal der Speere |
| Onyxias Hort | Marschen von Dustwallow 52,9 / 78,2 | 52 m | stimmt | Der Drachensumpf |
| Ragefireabgrund | Orgrimmar 53,2 / 48,7 | 9 m | stimmt | Orgrimmar |
| Scholomance | Westliche Pestländer 70,7 / 71,0 | 77 m | stimmt | Caer Darrow |
| Stratholme | Östliche Pestländer 26,9 / 11,8 | 39 m | stimmt | Stratholme |
| Terrasse des Formers | Un'Goro-Krater 48,1 / 6,1 | 0 m | stimmt | Marshals Zuflucht |
| Uldaman | Ödland 44,0 / 12,0 | 15 m | stimmt | Terrasse des Schöpfers |
| Versunkener Tempel | Sümpfe des Elends 69,6 / 53,7 | 7 m | stimmt | Tränenteich |
| Zul'Farrak | Tanaris 39,6 / 21,7 | 100 m | stimmt | Zul'Farrak |

## Geistheiler, die Wowhead kennt und die Karte nicht

Alle liegen in alten Zonen, die Leatrix Maps abdeckt, und fehlen dort. Ob sie im Spiel stehen (oder nur bei Ereignissen), ist offen, bis die Spalte „im Spiel“ eine Messung zeigt.

| Zone | x / y | Gebiet (Client) | im Spiel |
| --- | --- | --- | --- |
| Sümpfe des Elends | 27,4 / 59,6 | Sümpfe des Elends | – |
| Rotkammgebirge | 15,8 / 56,4 | Rotkammgebirge | – |
| Tirisfal | 17,4 / 67,4 | Der Flüsternde Wald | – |
| Östliche Pestländer | 33,4 / 79,4 | Darrowshire | – |
| Östliche Pestländer | 40,8 / 36,0 | Blackwoodsee | – |
| Östliche Pestländer | 70,4 / 54,4 | Kapelle des Hoffnungsvollen Lichts | – |
| Mulgore | 45,8 / 59,4 | Dorf der Bluthufe | – |
