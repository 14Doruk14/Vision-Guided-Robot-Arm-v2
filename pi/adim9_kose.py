"""Adım 9a denemesi: bir görüntüde tahta köşelerini bul, üstüne çiz, kaydet.
Kullanım: python adim9_kose.py bos_tahta.png [cikti.png]"""
import sys

import cv2
import numpy as np

from homografi import kose_bul

IC_KOSE = (7, 7)

giris = sys.argv[1]
cikti = sys.argv[2] if len(sys.argv) > 2 else "koseler.png"
resim = cv2.imread(giris)
koseler = kose_bul(resim, IC_KOSE)
if koseler is None:
    sys.exit(f"{giris}: köşe bulunamadı (tahta boş mu, tamamı görünüyor mu?)")

print(f"{len(koseler)} köşe bulundu")
print("ilk  köşe (piksel):", np.round(koseler[0], 1))
print("son  köşe (piksel):", np.round(koseler[-1], 1))
komsu = np.linalg.norm(np.diff(koseler.reshape(IC_KOSE[1], IC_KOSE[0], 2), axis=1), axis=2)
print(f"yan yana köşe aralığı: ort {komsu.mean():.2f} px, en az {komsu.min():.2f}, en çok {komsu.max():.2f}")

cv2.drawChessboardCorners(resim, IC_KOSE, koseler.reshape(-1, 1, 2).astype(np.float32), True)
cv2.circle(resim, tuple(int(v) for v in koseler[0]), 12, (0, 255, 255), 3)    # ilk köşe: sarı halka
cv2.imwrite(cikti, resim)
print("çizim:", cikti)