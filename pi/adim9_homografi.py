"""Adım 9b doğrulama: boş tahtadan homografi, köşe hatası, nesnelerin gerçek yerini görüntüye çiz."""
import os

import cv2
import numpy as np

from homografi import kose_bul, tahta_noktalari, homografi_bul, piksel_mm, mm_piksel

GORUNTULER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler")
NESNELER = {   # dunya_olustur.py NESNELER: kare_merkezi(sütun, satır) -> (x, y) mm
    "kup1": (132.5, -37.5), "kup2": (82.5, 37.5), "kup3": (207.5, -62.5),
    "silindir1": (182.5, 12.5), "silindir2": (207.5, 62.5)}

# 1) Boş tahtadan H
koseler = kose_bul(cv2.imread(os.path.join(GORUNTULER, "bos_tahta.png")))
mm = tahta_noktalari()
H = homografi_bul(koseler, mm)

# 2) Köşe hatası: köşe pikselini mm'ye çevir, bilinen mm ile karşılaştır
hata = np.linalg.norm(piksel_mm(H, koseler) - mm, axis=1)
print(f"Köşe hatası: ort {hata.mean():.3f} mm, en çok {hata.max():.3f} mm")

# 3) Nesnelerin gerçek mm yerini nesneli görüntüye çiz
resim = cv2.imread(os.path.join(GORUNTULER, "nesneli.png"))
for ad, xy in NESNELER.items():
    u, v = mm_piksel(H, xy)
    print(f"{ad:10s} {xy} mm -> piksel ({u:.1f}, {v:.1f})")
    cv2.circle(resim, (round(u), round(v)), 6, (0, 255, 0), -1)
    cv2.putText(resim, ad, (round(u) + 8, round(v) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
cv2.imwrite(os.path.join(GORUNTULER, "homografi_kontrol.png"), resim)
print("Çizim: goruntuler/homografi_kontrol.png")