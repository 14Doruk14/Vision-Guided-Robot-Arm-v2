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

KARE_MM = 25.0
UZAK_KOSE_MM = (220.0, 75.0)   # köşe 0 (görüntüde sol üst): kola en uzak satır, +y kenarı


def tahta_noktalari(ic_kose=(7, 7), kare=KARE_MM, kose0=UZAK_KOSE_MM):
    """kose_bul ile AYNI sırada her iç köşenin tahta (x, y) mm yeri: (N, 2) dizi."""
    sutun_say, satir_say = ic_kose
    r, c = np.divmod(np.arange(sutun_say * satir_say), sutun_say)   # satır no, sütun no
    x = kose0[0] - kare * r          # aşağı satır = kola yakın = x küçülür
    y = kose0[1] - kare * c          # sağa sütun = -y
    return np.stack([x, y], axis=1).astype(np.float32)


def homografi_bul(pikseller, mm_noktalar):
    """Piksel -> mm 3x3 matris; nokta sayısı < 4 ya da hesap başarısızsa None."""
    if len(pikseller) < 4 or len(pikseller) != len(mm_noktalar):
        return None
    H, _ = cv2.findHomography(np.float32(pikseller), np.float32(mm_noktalar))
    return H

def piksel_mm(H, pikseller):
    """Piksel (u, v) noktaları -> tahta (x, y) mm. Girdi (2,) ya da (N, 2); çıktı aynı biçimde."""
    p = np.float32(pikseller)
    tek = p.ndim == 1                                  # tek nokta mı verildi?
    sonuc = cv2.perspectiveTransform(p.reshape(-1, 1, 2), H).reshape(-1, 2)
    return sonuc[0] if tek else sonuc


def mm_piksel(H, mm_noktalar):
    """Ters yön: tahta (x, y) mm -> piksel (u, v). Doğrulama ve görüntüye çizim için."""
    return piksel_mm(np.linalg.inv(H), mm_noktalar)