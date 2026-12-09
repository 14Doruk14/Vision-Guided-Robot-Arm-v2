"""Adım 10b denemesi: lekeleri bul, merkezlerini mm'ye çevir, gerçek yerlerle karşılaştır."""
import os

import cv2
import numpy as np

from homografi import kose_bul, tahta_noktalari, homografi_bul, piksel_mm
from tespit import nesne_maskesi, nesneleri_bul, yukseklik_duzelt, ust_yuz_merkezi


GORUNTULER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler")
GERCEK = {"kup1": (132.5, -37.5), "kup2": (82.5, 37.5), "kup3": (207.5, -62.5),
          "silindir1": (182.5, 12.5), "silindir2": (207.5, 62.5)}
YUKSEKLIK = {"kup1": 20, "kup2": 30, "kup3": 20, "silindir1": 30, "silindir2": 30}

H = homografi_bul(kose_bul(cv2.imread(os.path.join(GORUNTULER, "bos_tahta.png"))), tahta_noktalari())
resim = cv2.imread(os.path.join(GORUNTULER, "nesneli.png"))

for n in nesneleri_bul(nesne_maskesi(resim)):
    xy = piksel_mm(H, n["merkez"])
    ad = min(GERCEK, key=lambda a: np.linalg.norm(np.subtract(GERCEK[a], xy)))   # en yakın gerçek nesne
    hata = np.linalg.norm(np.subtract(GERCEK[ad], xy))
    ust = ust_yuz_merkezi(resim, n["kontur"]) or n["merkez"]     # üst yüz bulunamazsa bütün lekenin merkezi
    duz_ust = yukseklik_duzelt(piksel_mm(H, ust), YUKSEKLIK[ad])
    hata_ust = np.linalg.norm(np.subtract(GERCEK[ad], duz_ust))
    duz = yukseklik_duzelt(xy, YUKSEKLIK[ad])
    hata_duz = np.linalg.norm(np.subtract(GERCEK[ad], duz))
    print(f"{ad:10s} hata: ham {hata:4.1f}  P2 {hata_duz:4.1f}  P3 {hata_ust:5.2f} mm")
    cv2.drawContours(resim, [n["kontur"]], -1, (0, 255, 0), 2)
    cv2.circle(resim, (round(n["merkez"][0]), round(n["merkez"][1])), 4, (0, 255, 255), -1)
    cv2.circle(resim, (round(ust[0]), round(ust[1])), 4, (255, 0, 255), -1)
cv2.imwrite(os.path.join(GORUNTULER, "nesneler.png"), resim)

