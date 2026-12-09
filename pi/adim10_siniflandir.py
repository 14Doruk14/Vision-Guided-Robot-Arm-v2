"""Adım 10c denemesi: her nesnenin sınıfı, rengi, yüksekliği ve konumu görüntüden; hiçbiri elle verilmez."""
import os

import cv2
import numpy as np

from homografi import kose_bul, tahta_noktalari, homografi_bul, piksel_mm
from tespit import (nesne_maskesi, nesneleri_bul, ust_yuz_maskesi, ust_yuz_merkezi, sinifla,
                    ust_yuz_kenari_mm, yukseklik_tahmini, yukseklik_duzelt, renk_adi)

GORUNTULER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler")
GERCEK = {  # ad: (tür, renk, (x, y) mm, yükseklik mm) - SADECE sonuçları karşılaştırmak için
    "kup1": ("kup", "kirmizi", (132.5, -37.5), 20), "kup2": ("kup", "kirmizi", (82.5, 37.5), 30),
    "kup3": ("kup", "kirmizi", (207.5, -62.5), 20), "kup4": ("kup", "mavi", (132.5, 62.5), 30),
    "kup5": ("kup", "kirmizi", (232.5, -12.5), 25),
    "silindir1": ("silindir", "mavi", (182.5, 12.5), 30), "silindir2": ("silindir", "mavi", (207.5, 62.5), 30),
    "silindir3": ("silindir", "kirmizi", (82.5, -62.5), 30),
}

H = homografi_bul(kose_bul(cv2.imread(os.path.join(GORUNTULER, "bos_tahta.png"))), tahta_noktalari())
resim = cv2.imread(os.path.join(GORUNTULER, "nesneli_10c.png"))
dogru = 0
for n in nesneleri_bul(nesne_maskesi(resim)):
    ust = ust_yuz_maskesi(resim, n["kontur"])
    kenar = ust_yuz_kenari_mm(ust, H)
    if kenar is None:
        print("üst yüz bulunamadı, atlandı")
        continue
    sinif, dolgunluk = sinifla(ust)
    renk = renk_adi(resim, ust)
    h = yukseklik_tahmini(kenar)
    merkez = ust_yuz_merkezi(resim, n["kontur"])
    xy = yukseklik_duzelt(piksel_mm(H, merkez), h)

    ad = min(GERCEK, key=lambda a: np.linalg.norm(np.subtract(GERCEK[a][2], xy)))   # en yakın gerçek nesne
    g_sinif, g_renk, g_xy, g_h = GERCEK[ad]
    tamam = sinif == g_sinif and renk == g_renk
    dogru += tamam
    hata = np.linalg.norm(np.subtract(g_xy, xy))
    print(f"{ad:10s} {sinif:8s} {renk:8s} dolgunluk {dolgunluk:.3f}  h {h:4.1f} ({g_h})  hata {hata:.2f} mm  {'OK' if tamam else 'YANLIŞ'}")

    u, v = round(merkez[0]), round(merkez[1])
    cv2.drawContours(resim, [n["kontur"]], -1, (0, 255, 0), 2)
    cv2.putText(resim, f"{sinif} {renk} {h:.0f}mm", (u - 70, v - 45), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 2)
print(f"{dogru}/{len(GERCEK)} doğru")
cv2.imwrite(os.path.join(GORUNTULER, "siniflandirma.png"), resim)