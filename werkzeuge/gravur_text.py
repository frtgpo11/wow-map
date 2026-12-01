"""Setzt Namen als echten Text im Stil der eingebrannten Gravuren aufs Holzkarten-Foto
(Land dunkles Brandbraun, Meer dunkles Blau, leicht weich).

Aufruf: python gravur_text.py QUELLE.jpg ZIEL.jpg
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SCHRIFT = r"C:\Daten\Projekte\WoW Map\docs\schriften\Cinzel.ttf"
# (Zeilen, Mittelpunkt x/y, Schriftgröße) – englisch wie die übrigen Gravuren (Beschluss 01.12.2026)
LAND, MEER = (48, 32, 18), (22, 40, 52)
NAMEN = [  # Zeilen, Mitte, Größe, Farbe (Land = Brandbraun, Meer = dunkles Blau wie die Meer-Gravuren)
    (["SHEN'DRALAS"], (352, 1466), 30, LAND),
    (["THE", "RIVERGLADES"], (3630, 1762), 30, MEER),
    (["DALARAN"], (3172, 1112), 30, LAND),
]


def setzen(img):
    for zeilen, (cx, cy), gr, farbe in NAMEN:
        ebene = Image.new("L", img.size, 0); d = ImageDraw.Draw(ebene)
        f = ImageFont.truetype(SCHRIFT, gr)
        hoehe = gr * 1.05; y = cy - hoehe * len(zeilen) / 2
        for z in zeilen:
            w = d.textlength(z, font=f)
            d.text((cx - w / 2, y), z, font=f, fill=240, stroke_width=1, stroke_fill=240)
            y += hoehe
        img = Image.composite(Image.new("RGB", img.size, farbe), img, ebene.filter(ImageFilter.GaussianBlur(0.6)))
    return img


if __name__ == "__main__":
    setzen(Image.open(sys.argv[1]).convert("RGB")).save(sys.argv[2], quality=95)
    print("beschriftet ->", sys.argv[2])
