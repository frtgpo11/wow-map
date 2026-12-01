"""Masken für die zu entfernenden Nicht-Forever-Regionen des Holzkarten-Fotos (4000x3150).
Land = helles Birkenholz in der Box (aufgefüllt + Schattenrand), dazu Rechtecke für eingravierte Namen im Meer."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import sys
REGIONEN = {
 "nordend":      {"box": (1380, 300, 2450, 1030), "text": [(1290,530,1430,610),(1290,690,1430,770),(1290,820,1430,890)], "frei": [(1680,140,2330,335)]},
 "dracheninseln":{"box": (2650, 390, 3170, 895),  "text": [(2660,700,2890,760),(2770,410,2910,480)], "frei": []},
 "verheerte":    {"box": (2320, 1030, 2720, 1470),"text": [(2540,1030,2710,1075),(2590,1120,2710,1165),(2570,1270,2690,1315),(2390,1360,2510,1470),(2370,1460,2680,1640),(2770,1210,2910,1280)], "frei": []},
 "kultiras":     {"box": (2660, 1500, 2925, 1850),"text": [(2840,1290,2970,1360),(2920,1430,3110,1485)], "frei": [(2925,1570,3020,1620)]},
 "zandalar":     {"box": (1950, 1840, 2310, 2195),"text": [(1990,1850,2130,1895),(1880,2130,2100,2200),(2540,1870,2760,2020)], "frei": []},
 "kezan":        {"box": (1540, 2030, 1745, 2235),"text": [(1430,2080,1540,2120)], "frei": []},
}
def maske(img, r):
    import cv2
    a = np.asarray(img).astype(int); R = 60
    x0,y0,x1,y1 = r["box"]; X0,Y0,X1,Y1 = max(0,x0-R),max(0,y0-R),min(img.width,x1+R),min(img.height,y1+R)
    c = a[y0:y1, x0:x1]; m = np.zeros((Y1-Y0, X1-X0), np.uint8)
    m[y0-Y0:y1-Y0, x0-X0:x1-X0] = (((c[...,0] > c[...,2] + 15) & (c[...,0] > 140)) * 255).astype(np.uint8)
    m = cv2.medianBlur(m, 7)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41,41)))  # Gravuren schließen
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31,31)))  # Schattenrand
    voll = np.zeros((img.height, img.width), np.uint8); voll[Y0:Y1, X0:X1] = m
    for b in r["text"]: voll[b[1]:b[3], b[0]:b[2]] = 255
    for b in r["frei"]: voll[b[1]:b[3], b[0]:b[2]] = 0
    return Image.fromarray(cv2.GaussianBlur(voll, (0,0), 7))
if __name__ == "__main__":
    img = Image.open(sys.argv[1]).convert('RGB'); ges = Image.new('L', img.size, 0)
    for n, r in REGIONEN.items():
        m = maske(img, r); m.save(f"maske_{n}.png"); ges = ImageChops.lighter(ges, m)
    ov = Image.composite(Image.new('RGB', img.size, (255,0,0)), img, ges.point(lambda v: v*6//10))
    ov.thumbnail((1000,1000)); ov.save(sys.argv[2], quality=80)
