"""Holt Schriften und Symbole aus dem lokalen Forever-Client (über Dateipfade, casc_lokal.Casc.fid).

- Schriften (Blizzard-Lizenz, nur lokal): docs/schriften/privat/  – gitignored, nie pushen.
- Symbole (BLP → PNG) als Kandidaten: daten/roh/symbole/        – gitignored, jederzeit neu baubar.
  Was auf der Karte verwendet wird, kopiert der Einbau-Schritt nach docs/bilder/symbole/.

Aufruf: python werkzeuge/hole_symbole.py
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from casc_lokal import Casc

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
ZIEL_SCHRIFT = os.path.join(PROJ, 'docs', 'schriften', 'privat')
ZIEL_SYMBOL = os.path.join(PROJ, 'daten', 'roh', 'symbole')

SCHRIFTEN = ['FRIZQT__.TTF', 'MORPHEUS.TTF', 'SKURRI.TTF', 'ARIALN.TTF']

SYMBOLE = [
    r'Interface\TaxiFrame\UI-Taxi-Icon-Green.blp', r'Interface\TaxiFrame\UI-Taxi-Icon-Red.blp',
    r'Interface\TaxiFrame\UI-Taxi-Icon-Yellow.blp', r'Interface\TaxiFrame\UI-Taxi-Icon-Gray.blp',
    r'Interface\TaxiFrame\UI-Taxi-Icon-White.blp',
    r'Interface\Minimap\POIIcons.blp', r'Interface\Minimap\ObjectIcons.blp', r'Interface\Minimap\ObjectIconsAtlas.blp',
    r'Interface\Minimap\Dungeon.blp', r'Interface\Minimap\Raid.blp',
    r'Interface\Minimap\Tracking\FlightMaster.blp', r'Interface\Minimap\Tracking\Innkeeper.blp',
    r'Interface\Minimap\Tracking\Banker.blp', r'Interface\Minimap\Tracking\Auctioneer.blp',
    r'Interface\WorldMap\Skull_64.blp', r'Interface\WorldMap\Skull_64Red.blp', r'Interface\WorldMap\Skull_64Grey.blp',
    r'Interface\Icons\Spell_Arcane_PortalStormWind.blp', r'Interface\Icons\Spell_Arcane_PortalIronForge.blp',
    r'Interface\Icons\Spell_Arcane_PortalDarnassus.blp', r'Interface\Icons\Spell_Arcane_PortalOrgrimmar.blp',
    r'Interface\Icons\Spell_Arcane_PortalUnderCity.blp', r'Interface\Icons\Spell_Arcane_PortalThunderBluff.blp',
    r'Interface\Icons\Spell_Arcane_TeleportStormWind.blp', r'Interface\Icons\Ability_Mount_Gryphon_01.blp',
    r'Interface\Icons\Ability_Mount_Wyvern_01.blp', r'Interface\Icons\INV_Misc_Anchor.blp',
    r'Interface\Icons\Spell_Holy_Resurrection.blp', r'Interface\Icons\INV_Misc_Map_01.blp',
    r'Interface\Icons\Ability_Hunter_EagleEye.blp', r'Interface\Icons\INV_Misc_Spyglass_02.blp',
    r'Interface\Icons\Spell_Shadow_DeathScream.blp', r'Interface\Icons\Achievement_Boss_Ragnaros.blp',
    r'Interface\Icons\INV_Misc_Head_Dragon_Black.blp', r'Interface\Icons\Spell_Arcane_PortalDalaran.blp',
    r'Interface\Icons\Spell_Fire_SelfDestruct.blp', r'Interface\Icons\Trade_Engineering.blp',
    r'Interface\Icons\Spell_Arcane_Blink.blp', r'Interface\Icons\Ability_Townwatch.blp',
    r'Interface\Icons\INV_Misc_Rune_01.blp',
    r'Interface\WorldStateFrame\AllianceFlag.blp', r'Interface\WorldStateFrame\HordeFlag.blp',
    r'Interface\Common\Indicator-Gray.blp', r'Interface\Minimap\MiniMap-QuestArrow.blp',
    r'Interface\Minimap\Vehicle-Air-Alliance.blp', r'Interface\Minimap\Vehicle-Air-Horde.blp',
    r'Interface\Minimap\Vehicle-Air-Occupied.blp', r'Interface\Minimap\Vehicle-Boat.blp',
    r'Interface\Timer\Alliance-Logo.blp', r'Interface\Timer\Horde-Logo.blp',    # Wappen-Gravur der Holzkarte
]
LFG = ['Dungeon', 'Raid', 'Deadmines', 'BlackfathomDeeps', 'BlackrockDepths', 'BlackrockSpire', 'DireMaul', 'Gnomeregan',
       'Maraudon', 'MoltenCore', 'Onyxia', 'OnyxiasLair', 'RagefireChasm', 'RazorfenDowns', 'RazorfenKraul', 'ScarletMonastery',
       'Scholomance', 'ShadowfangKeep', 'Stratholme', 'SunkenTemple', 'TheStockade', 'Stockade', 'Uldaman', 'WailingCaverns',
       'ZulFarrak', 'ZulGurub', 'BlackwingLair', 'AhnQiraj', 'AQ_Ruins', 'AQ_Temple', 'AhnQirajRuins', 'AhnQirajTemple',
       'Naxxramas', 'Ruins', 'Temple', 'Hyjal', 'HyjalPast', 'CavernsOfTime', 'Karazhan', 'Zul\'Aman', 'ZulAman',
       'Ragefire', 'ScarletHalls', 'ShadowFang', 'BlackrockMountain', 'Ahn\'Qiraj', 'Base', 'Background']
SYMBOLE += [r'Interface\LFGFrame\LFGIcon-%s.blp' % n for n in LFG]


# Auf der Karte verwendete Symbole (Auswahl im Musterblatt, 30.11.2026) → docs/bilder/symbole/<name>.webp, 128 px.
# Blizzard-Grafik, für die Gilde freigegeben wie die Kartengrafik.
ZIEL_KARTE = os.path.join(PROJ, 'docs', 'bilder', 'symbole')
VERWENDET = {
    'greif': 'Icons_Ability_Mount_Gryphon_01', 'windreiter': 'Icons_Ability_Mount_Wyvern_01',
    'flugmeister': 'Minimap_Tracking_FlightMaster',
    'anker': 'Icons_INV_Misc_Anchor', 'zeppelin': 'Minimap_Vehicle-Air-Horde', 'bahn': 'Icons_Trade_Engineering',
    'geist': 'Icons_Spell_Holy_Resurrection', 'schaedel': 'WorldMap_Skull_64Red',
    'stadt-sturmwind': 'Icons_Spell_Arcane_PortalStormWind', 'stadt-eisenschmiede': 'Icons_Spell_Arcane_PortalIronForge',
    'stadt-darnassus': 'Icons_Spell_Arcane_PortalDarnassus', 'stadt-orgrimmar': 'Icons_Spell_Arcane_PortalOrgrimmar',
    'stadt-unterstadt': 'Icons_Spell_Arcane_PortalUnderCity', 'stadt-donnerfels': 'Icons_Spell_Arcane_PortalThunderBluff',
    'portal': 'Icons_Spell_Arcane_Blink',
    'gasthaus': 'Icons_INV_Misc_Rune_01',  # Ruhestein (wie Gastwirt-Symbol in NaowhForever)
}
VERWENDET.update({'lfg-' + n.lower(): 'LFGFrame_LFGIcon-' + n for n in [
    'Dungeon', 'Raid', 'RagefireChasm', 'Deadmines', 'WailingCaverns', 'ShadowfangKeep', 'BlackfathomDeeps', 'RazorfenKraul',
    'Gnomeregan', 'ScarletMonastery', 'RazorfenDowns', 'Uldaman', 'Maraudon', 'SunkenTemple', 'BlackrockDepths', 'DireMaul',
    'Scholomance', 'Stratholme', 'ZulGurub', 'HyjalPast']})


def kartensymbole():
    os.makedirs(ZIEL_KARTE, exist_ok=True)
    for ziel, quelle in VERWENDET.items():
        im = Image.open(os.path.join(ZIEL_SYMBOL, quelle + '.png')).convert('RGBA')
        if max(im.size) < 128:
            im = im.resize((128, round(128 * im.height / im.width)), Image.LANCZOS)
        elif max(im.size) > 128:
            im.thumbnail((128, 128), Image.LANCZOS)
        im.save(os.path.join(ZIEL_KARTE, ziel + '.webp'), quality=90, method=6)
    print(len(VERWENDET), 'Kartensymbole nach', ZIEL_KARTE)


def main():
    c = Casc()
    os.makedirs(ZIEL_SCHRIFT, exist_ok=True); os.makedirs(ZIEL_SYMBOL, exist_ok=True)
    for s in SCHRIFTEN:
        d = c.lese_pfad('Fonts\\' + s)
        if d:
            open(os.path.join(ZIEL_SCHRIFT, s), 'wb').write(d)
            print('Schrift', s, len(d))
        else:
            print('fehlt  ', s)
    n = 0
    for p in SYMBOLE:
        d = c.lese_pfad(p)
        if not d:
            continue
        name = p.split('\\', 1)[1].replace('\\', '_')[:-4] + '.png'
        try:
            Image.open(io.BytesIO(d)).convert('RGBA').save(os.path.join(ZIEL_SYMBOL, name))
            n += 1
        except Exception as e:
            print('BLP-Fehler', p, e)
    print(n, 'Symbole nach', ZIEL_SYMBOL)
    kartensymbole()


if __name__ == '__main__':
    main()
