"""Maskiertes Inpainting eines Kartenausschnitts über die lokale ComfyUI-API.

Nur der Bereich um die Maske wird an die Bild-KI geschickt; das Ergebnis wird
mit der (weichen) Maske über das Original gelegt. Alles außerhalb bleibt pixelgleich.

Aufruf:
  python comfy_inpaint.py QUELLE.jpg MASKE.png ZIEL.jpg "Prompt" [--seed N] [--rand 160]
"""
import argparse, io, json, time, uuid, urllib.request
from PIL import Image
import numpy as np

import os
# Eigener Server mit --disable-dynamic-vram (Desktop-Standard stürzt auf der RX 9060 XT ab)
API = os.environ.get("COMFY_API", "http://127.0.0.1:8189")
CKPT = "sd_xl_base_1.0.safetensors"
UNET = "sdxl_inpainting_0.1_fp16.safetensors"
NEG = ("text, letters, words, writing, label, signature, watermark, island, land, "
       "mountains, trees, buildings, light birch wood, blurry, photo of a person")


def hochladen(img, name):
    buf = io.BytesIO(); img.save(buf, "PNG")
    grenze = uuid.uuid4().hex
    body = (f"--{grenze}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
            f"Content-Type: image/png\r\n\r\n").encode() + buf.getvalue() + \
           f"\r\n--{grenze}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{grenze}--\r\n".encode()
    req = urllib.request.Request(f"{API}/upload/image", body,
                                 {"Content-Type": f"multipart/form-data; boundary={grenze}"})
    return json.load(urllib.request.urlopen(req))["name"]


def workflow(bild, maske, prompt, seed, schritte, cfg, denoise=1.0):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "3": {"class_type": "LoadImage", "inputs": {"image": bild}},
        "4": {"class_type": "LoadImageMask", "inputs": {"image": maske, "channel": "red"}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["1", 1]}},
        "7": {"class_type": "InpaintModelConditioning",
              "inputs": {"positive": ["5", 0], "negative": ["6", 0], "vae": ["1", 2],
                         "pixels": ["3", 0], "mask": ["4", 0], "noise_mask": True}},
        "8": {"class_type": "KSampler",
              "inputs": {"model": ["2", 0], "positive": ["7", 0], "negative": ["7", 1],
                         "latent_image": ["7", 2], "seed": seed, "steps": schritte, "cfg": cfg,
                         "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": denoise}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["1", 2]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "karte_inpaint"}},
    }


def ausfuehren(wf):
    req = urllib.request.Request(f"{API}/prompt", json.dumps({"prompt": wf}).encode(),
                                 {"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    while True:
        h = json.load(urllib.request.urlopen(f"{API}/history/{pid}"))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise SystemExit(json.dumps(st, indent=1)[:2000])
            bilder = h[pid]["outputs"]["10"]["images"]
            b = bilder[0]
            url = f"{API}/view?filename={b['filename']}&subfolder={b['subfolder']}&type={b['type']}"
            return Image.open(io.BytesIO(urllib.request.urlopen(url).read())).convert("RGB")
        time.sleep(2)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("quelle"); p.add_argument("maske"); p.add_argument("ziel"); p.add_argument("prompt")
    p.add_argument("--seed", type=int, default=1); p.add_argument("--rand", type=int, default=160)
    p.add_argument("--schritte", type=int, default=30); p.add_argument("--cfg", type=float, default=6.0)
    p.add_argument("--denoise", type=float, default=1.0, help="<1 = nur glätten, Vorlage bleibt erkennbar")
    p.add_argument("--vorfuellen", action="store_true", help="Maske vorab mit Umgebung füllen (für Entfernen)")
    p.add_argument("--neg", default="", help="zusätzlicher Negativ-Prompt")
    a = p.parse_args()
    global NEG
    if a.neg:
        NEG = a.neg + ", " + NEG

    img = Image.open(a.quelle).convert("RGB"); mk = Image.open(a.maske).convert("L")
    ys, xs = np.nonzero(np.asarray(mk) > 8)
    x0, y0 = max(0, xs.min() - a.rand), max(0, ys.min() - a.rand)
    x1, y1 = min(img.width, xs.max() + a.rand), min(img.height, ys.max() + a.rand)
    box = (x0, y0, x1, y1)
    w, h = x1 - x0, y1 - y0
    s = 1024 / max(w, h)
    gw, gh = int(w * s) // 8 * 8, int(h * s) // 8 * 8
    ausschnitt = img.crop(box)
    if a.vorfuellen:
        # Maskierte Fläche vorab mit der Umgebung füllen (OpenCV Telea), damit die KI keine Inselreste aufgreift
        import cv2
        arr = cv2.cvtColor(np.asarray(ausschnitt), cv2.COLOR_RGB2BGR)
        hart = (np.asarray(mk.crop(box)) > 20).astype(np.uint8) * 255
        arr = cv2.inpaint(arr, hart, 25, cv2.INPAINT_TELEA)
        ausschnitt = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))
    ib = ausschnitt.resize((gw, gh), Image.LANCZOS)
    mb = mk.crop(box).resize((gw, gh), Image.LANCZOS)

    n1 = hochladen(ib, "karte_ausschnitt.png"); n2 = hochladen(mb.convert("RGB"), "karte_maske.png")
    erg = ausfuehren(workflow(n1, n2, a.prompt, a.seed, a.schritte, a.cfg, a.denoise)).resize((w, h), Image.LANCZOS)

    neu = img.copy()
    neu.paste(Image.composite(erg, img.crop(box), mk.crop(box)), box[:2])
    neu.save(a.ziel, quality=95)
    print("Ausschnitt", box, "->", a.ziel)


if __name__ == "__main__":
    main()
