"""Holzkarte (Foto, nur privat): richtet alle Fotos aus referenz/holzkarte auf ein Referenzfoto aus (SIFT + Homographie)
und bildet je Pixel den Median – Glasspiegelungen, die auf jedem Foto woanders liegen, verschwinden weitgehend.
Ergebnis: daten/privat/holzfoto_stapel.jpg und entzerrt holzfoto_gerade.jpg (nicht im Repository, siehe .gitignore).
Die Eckpunkte gelten für Referenzfoto Nr. 3 (IMG_20261128_125957.jpg).
"""
import glob, os, sys
import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HIER, '..')
fotos = sorted(glob.glob(os.path.join(PROJ, 'referenz', 'holzkarte', '*.jpg')))
REF = int(sys.argv[1]) if len(sys.argv) > 1 else 3
SK = 0.4   # Merkmalssuche verkleinert


def lade(p):
    return cv2.imread(p, cv2.IMREAD_COLOR)


def main():
    sift = cv2.SIFT_create(6000)
    ref = lade(fotos[REF]); h, w = ref.shape[:2]
    rk = cv2.resize(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None, fx=SK, fy=SK)
    kr, dr = sift.detectAndCompute(rk, None)
    matcher = cv2.FlannBasedMatcher({'algorithm': 1, 'trees': 5}, {'checks': 64})
    stapel = [ref]
    for i, p in enumerate(fotos):
        if i == REF:
            continue
        im = lade(p)
        ik = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None, fx=SK, fy=SK)
        ki, di = sift.detectAndCompute(ik, None)
        paare = [m for m, n in matcher.knnMatch(di, dr, k=2) if m.distance < 0.7 * n.distance]
        src = np.float32([ki[m.queryIdx].pt for m in paare]) / SK
        dst = np.float32([kr[m.trainIdx].pt for m in paare]) / SK
        Hm, inl = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
        print(os.path.basename(p), len(paare), 'Paare,', int(inl.sum()), 'passend')
        grob = cv2.warpPerspective(im, Hm, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        # Feinausrichtung: Holzschichten liegen in verschiedener Höhe (Parallaxe) → dichter optischer Fluss
        FS = 0.5
        a = cv2.resize(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None, fx=FS, fy=FS)
        b = cv2.resize(cv2.cvtColor(grob, cv2.COLOR_BGR2GRAY), None, fx=FS, fy=FS)
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        fl = dis.calc(a, b, None)
        fl = cv2.resize(fl, (w, h)) / FS
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        fein = cv2.remap(grob, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        rest = float(np.mean(cv2.absdiff(cv2.resize(cv2.cvtColor(fein, cv2.COLOR_BGR2GRAY), None, fx=FS, fy=FS), a)))
        print('   Restabweichung', round(rest, 1))
        if inl.sum() < 1500:
            print('   zu ungenau, übersprungen'); continue
        stapel.append(fein)
    # Spiegelungen sind hell → unteres Quantil statt Median nimmt sie noch besser heraus
    st = np.stack(stapel)
    erg = np.percentile(st, 30, axis=0).astype(np.uint8) if len(stapel) >= 5 else np.median(st, axis=0).astype(np.uint8)
    os.makedirs(os.path.join(PROJ, 'daten', 'privat'), exist_ok=True)
    cv2.imwrite(os.path.join(PROJ, 'daten', 'privat', 'holzfoto_stapel.jpg'), erg, [cv2.IMWRITE_JPEG_QUALITY, 95])
    cv2.imwrite(os.path.join(PROJ, 'daten', 'privat', 'holzfoto_ref.jpg'), ref, [cv2.IMWRITE_JPEG_QUALITY, 92])
    # Entzerren: innere Ecken der Holzplatte im Referenzfoto (oben links, oben rechts, unten rechts, unten links)
    ecken = np.float32([[543, 378], [5042, 300], [5294, 3879], [450, 4022]])
    BW, BH = 5200, 4000
    M = cv2.getPerspectiveTransform(ecken, np.float32([[0, 0], [BW, 0], [BW, BH], [0, BH]]))
    gerade = cv2.warpPerspective(erg, M, (BW, BH), flags=cv2.INTER_CUBIC)
    lab = cv2.cvtColor(gerade, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(2.0, (8, 8)).apply(lab[..., 0])   # Stapel ist durch das Quantil etwas dunkler
    cv2.imwrite(os.path.join(PROJ, 'daten', 'privat', 'holzfoto_gerade.jpg'), cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print('fertig')


if __name__ == '__main__':
    main()
