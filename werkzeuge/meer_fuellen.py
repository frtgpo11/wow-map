"""Füllt eine Maske mit echten Meeresstücken aus der Karte (gekachelt, zufällig gespiegelt,
weich überblendet). Danach glättet comfy_inpaint.py die Übergänge mit niedriger Stärke.

Aufruf:
  python meer_fuellen.py QUELLE.jpg MASKE.png ZIEL.jpg x0 y0 x1 y1 [--seed N]
  (x0..y1 = sauberer Meeresausschnitt ohne Land/Schrift als Kachelvorlage)
"""
import argparse, random
import numpy as np
from PIL import Image, ImageFilter


def main():
    p = argparse.ArgumentParser()
    p.add_argument("quelle"); p.add_argument("maske"); p.add_argument("ziel")
    p.add_argument("box", type=int, nargs=4); p.add_argument("--seed", type=int, default=3)
    a = p.parse_args()
    rnd = random.Random(a.seed)

    img = Image.open(a.quelle).convert("RGB"); mk = Image.open(a.maske).convert("L")
    vorlage = img.crop(tuple(a.box))
    k = min(vorlage.size)
    ys, xs = np.nonzero(np.asarray(mk) > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

    # Kacheln mit 1/3 Überlappung, jede mit weichem Rand, gewichtet aufsummiert
    schritt = int(k * 0.66)
    rand = np.ones((k, k), np.float32)
    f = int(k * 0.2)
    rampe = np.linspace(0, 1, f, dtype=np.float32)
    rand[:f] *= rampe[:, None]; rand[-f:] *= rampe[::-1][:, None]
    rand[:, :f] *= rampe[None]; rand[:, -f:] *= rampe[::-1][None]
    w, h = x1 - x0 + k, y1 - y0 + k
    summe = np.zeros((h, w, 3), np.float32); gew = np.zeros((h, w, 1), np.float32)
    for ty in range(0, h - k + 1, schritt):
        for tx in range(0, w - k + 1, schritt):
            ox, oy = rnd.randint(0, vorlage.width - k), rnd.randint(0, vorlage.height - k)
            t = vorlage.crop((ox, oy, ox + k, oy + k))
            if rnd.random() < .5: t = t.transpose(Image.FLIP_LEFT_RIGHT)
            if rnd.random() < .5: t = t.transpose(Image.FLIP_TOP_BOTTOM)
            summe[ty:ty + k, tx:tx + k] += np.asarray(t, np.float32) * rand[..., None]
            gew[ty:ty + k, tx:tx + k] += rand[..., None]
    fuell = Image.fromarray((summe / np.maximum(gew, 1e-3)).clip(0, 255).astype(np.uint8))
    fuell = fuell.crop((k // 2, k // 2, k // 2 + x1 - x0, k // 2 + y1 - y0))

    neu = img.copy()
    teil = Image.composite(fuell, img.crop((x0, y0, x1, y1)), mk.crop((x0, y0, x1, y1)))
    neu.paste(teil, (x0, y0))
    neu.save(a.ziel, quality=95)
    print("gefüllt", (x0, y0, x1, y1), "->", a.ziel)


if __name__ == "__main__":
    main()
