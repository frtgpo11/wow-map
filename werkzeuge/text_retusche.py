"""Entfernt eingebrannte Beschriftungen aus den Ingame-Zonenbildern (für die Gravur der eigenen Designs).

Die Zonenkarten des Clients enthalten Ortsnamen als Teil der Grafik, teils englisch (z. B. „CROSSROADS“).
In den Designs sollen nur unsere eigenen, deutschen Beschriftungen stehen. Erkennung ohne OCR:
buchstabengroße dunkle Striche (Hochpass), die in einer Zeile mit ähnlicher Höhe und kleinem Abstand
liegen (mind. 3), werden maskiert und per Inpainting übermalt. Kleine Reste sind möglich.
"""
import cv2
import numpy as np


def finde_text(bgr, a):
    g=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY).astype(np.float32)
    hp=cv2.GaussianBlur(g,(0,0),3)-g
    bw=((hp>10)&(a>250)).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(bw,8)
    kand=[i for i in range(1,n) if 5<=st[i,3]<=26 and 2<=st[i,2]<=30 and st[i,4]>=8]
    box={i:st[i] for i in kand}
    # Nachbarn in einer Zeile: ähnliche Höhe, gleiche Mitte, kleiner Abstand
    nb={i:[] for i in kand}
    arr=np.array([[st[i,0],st[i,1],st[i,2],st[i,3]] for i in kand]) if kand else np.zeros((0,4))
    for k,i in enumerate(kand):
        x,y,w,h=arr[k]; cy=y+h/2
        for k2 in range(k+1,len(kand)):
            x2,y2,w2,h2=arr[k2]
            if not (0.6<h/h2<1.6): continue
            if abs((y2+h2/2)-cy)>0.3*max(h,h2): continue
            gap=max(x2-(x+w), x-(x2+w2))
            if gap<1.3*max(h,h2): nb[i].append(kand[k2]); nb[kand[k2]].append(i)
    # Ketten finden
    gesehen=set(); maske=np.zeros(a.shape,np.uint8); boxes=[]
    for i in kand:
        if i in gesehen or not nb[i]: continue
        stapel=[i]; kette=[]
        while stapel:
            j=stapel.pop()
            if j in gesehen: continue
            gesehen.add(j); kette.append(j); stapel+=nb[j]
        if len(kette)>=3:
            xs=[st[j,0] for j in kette]; ys=[st[j,1] for j in kette]; xe=[st[j,0]+st[j,2] for j in kette]; ye=[st[j,1]+st[j,3] for j in kette]
            hmed=np.median([st[j,3] for j in kette])
            breite=max(xe)-min(xs)
            if breite<2.5*hmed: continue
            for j in kette: maske[lab==j]=255
            boxes.append((min(xs),min(ys),max(xe),max(ye)))
    maske=cv2.dilate(maske,np.ones((5,5),np.uint8))
    return maske, boxes


def retusche(bgr, a):
    """BGR-Bild + Alpha → (retuschiertes BGR, Maske)."""
    m, b = finde_text(bgr, a)
    return cv2.inpaint(bgr, m, 4, cv2.INPAINT_TELEA), m
