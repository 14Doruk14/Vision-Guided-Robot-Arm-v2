"""Robot Kol 2 - kamera pikseli <-> tahta/masa mm (adım 9).
Sadece sayı ve görüntü dizisi alır, döndürür (kamera, ROS, ekran yok)."""
import cv2
import numpy as np


def kose_bul(goruntu, ic_kose=(7, 7)):
    """Boş tahta görüntüsünde iç köşelerin piksel yerleri: (N, 2) dizi, satır satır sıralı; bulunamazsa None.
    ic_kose = (sütun, satır) iç köşe sayısı: 8x8 karelik tahtada (7, 7)."""
    gri = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY) if goruntu.ndim == 3 else goruntu
    bulundu, koseler = cv2.findChessboardCorners(
        gri, ic_kose, cv2.CALIB_CB_ADAPTIVE_THRESH | cv2.CALIB_CB_NORMALIZE_IMAGE)
    if not bulundu:
        return None
    kriter = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.01)
    koseler = cv2.cornerSubPix(gri, koseler, (5, 5), (-1, -1), kriter)
    return koseler.reshape(-1, 2)