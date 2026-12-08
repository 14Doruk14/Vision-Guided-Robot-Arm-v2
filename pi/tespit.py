"""Robot Kol 2 - nesne tespiti (adım 10). Sadece görüntü dizisi alır, dizi/sayı döndürür."""

import cv2
import numpy as np

S_ESIK = 100          # doygunluk eşiği: tahta/gölge ~0, masa ~77, nesneler ~160+
CEKIRDEK = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def nesne_maskesi(goruntu, s_esik=S_ESIK):
    """Renkli (doygun) pikseller 255, gerisi 0 olan maske. Rengin kendisine bakmaz, sadece 'renkli mi'ye."""
    hsv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2HSV)
    maske = np.where(hsv[:, :, 1] > s_esik, 255, 0).astype(np.uint8)
    maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, CEKIRDEK)    # tek tük gürültü noktalarını sil
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, CEKIRDEK)   # nesne içindeki küçük delikleri kapat
    return maske

EN_AZ_ALAN = 300      # piksel²: bundan küçük lekeler gürültü (en küçük küp ~2100)


def nesneleri_bul(maske, en_az_alan=EN_AZ_ALAN):
    """Maskedeki her leke için {'kontur', 'alan', 'merkez' (u, v)} sözlüğü; büyükten küçüğe sıralı liste."""
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    nesneler = []
    for k in konturlar:
        M = cv2.moments(k)
        if M["m00"] < en_az_alan:          # m00 = alan
            continue
        merkez = (M["m10"] / M["m00"], M["m01"] / M["m00"])
        nesneler.append({"kontur": k, "alan": M["m00"], "merkez": merkez})
    return sorted(nesneler, key=lambda n: n["alan"], reverse=True)