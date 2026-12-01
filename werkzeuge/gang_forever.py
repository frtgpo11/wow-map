"""Entfernt Nicht-Forever-Gravuren und -Gebiete aus dem Holzkarten-Foto, Punkt für Punkt als eigene Version.
typ "meer": Fläche wird zu Meer (meer_fuellen.py + comfy_inpaint.py Stärke 0,5)
typ "land": Gravur auf Birkenholz wird geglättet (Telea-Vorfüllung + comfy_inpaint.py Stärke 0,55)

Aufruf (im Ordner daten/privat/forever_karte):
  python ../../../werkzeuge/gang_forever.py 1|2 START.jpg ERSTE_VERSIONSNUMMER
"""
import subprocess, sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from masken_forever import maske

W = os.path.dirname(os.path.abspath(__file__))
MEER_MITTE = "2344 2060 2776 2492"
MEER_NORD = "2440 260 2700 660"
P_MEER = ("top-down photo of a laser-cut layered plywood relief map, open ocean, stacked blue-stained wooden layers "
          "with organic stepped contour edges, dark charred cut edges, soft drop shadows, teal blue wood grain")
N_MEER = "islands, islets, white wood pieces, engraved text, calligraphy, scribbles"
P_LAND = "top-down photo of light birch plywood surface, laser engraved relief map, fine natural wood grain, smooth"
N_LAND = "text, letters, words, calligraphy, scribbles, icons, buildings, blue"

LEER = (0, 0, 1, 1)
GANG = {
 1: [
  ("lordanel",   "meer", LEER, [(315,830,470,875)], MEER_MITTE),
  ("azuremyst",  "meer", (220,890,380,1065), [(135,985,250,1025),(190,1055,340,1125)], MEER_MITTE),
  ("firelands",  "land", LEER, [(485,1065,620,1130)], None),
  ("whispering", "meer", LEER, [(890,1270,1080,1325)], MEER_MITTE),
  ("theramore_ruinen", "meer", LEER, [(865,1675,1070,1745)], MEER_MITTE),
  ("tolvir",     "meer", LEER, [(595,2340,790,2415)], MEER_MITTE),
  ("silvermoon", "meer", LEER, [(3640,565,3815,615)], MEER_NORD),
  ("zulaman",    "land", LEER, [(3500,810,3690,855)], None),
  ("fuselight",  "land", LEER, [(3625,1550,3770,1595)], None),
  ("bogpaddle",  "meer", LEER, [(3600,1865,3750,1915)], MEER_MITTE),
  ("kultiras_rest", "meer", LEER, [(2480,1700,2620,1790)], MEER_MITTE),
 ],
 2: [
  ("nordrassil", "land", LEER, [(745,975,890,1060)], None),
  ("mojencray",  "meer", LEER, [(900,1900,1025,1980)], MEER_MITTE),
  ("telabim",    "meer", (1190,1925,1375,2100), [(1110,1990,1225,2055)], MEER_MITTE),
  ("schattenhochland", "meer", (3590,1250,3840,1540), [(3565,1255,3730,1325),(3465,1300,3650,1395),(3570,1445,3790,1530)], MEER_MITTE),
  ("quelthalas", "meer", (3400,450,3900,830), [], MEER_NORD),
 ],
 3: [  # Nachbesserung nach Sichtprüfung v24
  ("fuselight2", "land", LEER, [(3420,1550,3600,1595)], None),
  ("redoubt_rest", "land", LEER, [(3480,1370,3600,1410)], None),
  ("bogpaddle2", "meer", LEER, [(3470,1830,3650,1890)], MEER_MITTE),
  ("telabim2",   "meer", LEER, [(1180,1890,1400,2110)], MEER_MITTE),
  ("kerbe_west", "meer", LEER, [(230,1030,340,1120)], MEER_MITTE),
  ("dunst_ost",  "glatt", LEER, [(3460,1280,3720,1460),(3600,1540,3780,1600)], None),
 ],
}

if __name__ == "__main__":
    gang, vor, nr = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    for name, typ, box, text, quelle in GANG[gang]:
        v = f"v{nr:02d}"
        img = Image.open(vor).convert("RGB")
        mk = maske(img, {"box": box, "text": text, "frei": []}); mf = f"maske_{name}.png"; mk.save(mf)
        ziel = f"{v}_{name}_entfernt.jpg"
        if typ == "meer":
            zw = f"{v}a_{name}_meerkopie.jpg"
            subprocess.run([sys.executable, f"{W}/meer_fuellen.py", vor, mf, zw, *quelle.split()], check=True)
            subprocess.run([sys.executable, f"{W}/comfy_inpaint.py", zw, mf, ziel, P_MEER, "--seed", "5",
                            "--denoise", "0.5", "--neg", N_MEER, "--rand", "120"], check=True)
        elif typ == "glatt":  # nur Struktur nachschärfen, keine Vorfüllung
            subprocess.run([sys.executable, f"{W}/comfy_inpaint.py", vor, mf, ziel, P_MEER, "--seed", "9",
                            "--denoise", "0.62", "--neg", N_MEER, "--rand", "120"], check=True)
        else:
            subprocess.run([sys.executable, f"{W}/comfy_inpaint.py", vor, mf, ziel, P_LAND, "--seed", "5",
                            "--denoise", "0.55", "--vorfuellen", "--neg", N_LAND, "--rand", "120"], check=True)
        vor, nr = ziel, nr + 1
    print("FERTIG", vor)
