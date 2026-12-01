"""Startet ComfyUI mit Umweg um einen ROCm-7.14-Fehler auf der RX 9060 XT (gfx1200, Windows):
jede fp32-Matrix-/Faltungsrechnung auf der GPU stürzt ab (0xC0000005), bf16/fp16 laufen.
Die betroffenen Funktionen rechnen fp32-GPU-Eingaben daher in bf16 und geben fp32 zurück.

Aufruf (aus beliebigem Ordner):
  <ComfyUI>\\.venv\\Scripts\\python.exe comfy_start_amd.py [ComfyUI-Argumente ...]
"""
import os, sys, runpy, functools
import torch
import torch.nn.functional as F

COMFY = r"C:\Users\Volibear\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI"
ZIEL = torch.bfloat16


def _umleiten(fn):
    @functools.wraps(fn)
    def neu(*args, **kw):
        betroffen = any(isinstance(a, torch.Tensor) and a.is_cuda and a.dtype == torch.float32
                        for a in list(args) + list(kw.values()))
        if not betroffen:
            return fn(*args, **kw)
        conv = lambda a: a.to(ZIEL) if isinstance(a, torch.Tensor) and a.is_cuda and a.dtype == torch.float32 else a
        r = fn(*[conv(a) for a in args], **{k: conv(v) for k, v in kw.items()})
        return r.float() if isinstance(r, torch.Tensor) else r
    return neu


for name in ["linear", "conv1d", "conv2d", "conv3d", "conv_transpose2d", "scaled_dot_product_attention"]:
    setattr(F, name, _umleiten(getattr(F, name)))
for name in ["matmul", "mm", "bmm", "baddbmm", "addmm", "einsum", "conv2d"]:
    setattr(torch, name, _umleiten(getattr(torch, name)))
_mm = torch.Tensor.__matmul__
torch.Tensor.__matmul__ = _umleiten(_mm)

if __name__ == "__main__":
    os.chdir(COMFY)
    sys.path.insert(0, COMFY)
    sys.argv = ["main.py"] + sys.argv[1:]
    runpy.run_path("main.py", run_name="__main__")
