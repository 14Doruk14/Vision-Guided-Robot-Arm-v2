"""Adım 10a denemesi: nesneli görüntüden maske çıkar, kaydet, kaç nesne var say."""
import os

import cv2

from tespit import nesne_maskesi

GORUNTULER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler")

for ad in ("bos_tahta", "nesneli"):
    resim = cv2.imread(os.path.join(GORUNTULER, ad + ".png"))
    maske = nesne_maskesi(resim)
    sayi, _ = cv2.connectedComponents(maske)          # 0 = arka plan da sayılır
    print(f"{ad:10s} beyaz piksel: {cv2.countNonZero(maske):6d}   leke sayısı: {sayi - 1}")
    cv2.imwrite(os.path.join(GORUNTULER, ad + "_maske.png"), maske)