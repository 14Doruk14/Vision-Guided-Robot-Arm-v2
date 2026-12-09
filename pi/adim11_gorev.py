"""Adım 11a-3: görev planı (kuru çalıştırma). Algıla -> en yakından başla -> planla; ulaşılamayanları raporla."""
import math
import os

import cv2

from gorev import ara_noktalar, acilara_cevir
from homografi import kose_bul, tahta_noktalari, homografi_bul
from tespit import nesneleri_tani

GORUNTULER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler")

H = homografi_bul(kose_bul(cv2.imread(os.path.join(GORUNTULER, "bos_tahta.png"))), tahta_noktalari())
resim = cv2.imread(os.path.join(GORUNTULER, "nesneli_10c.png"))
nesneler = sorted(nesneleri_tani(resim, H), key=lambda n: math.hypot(*n["xy"]))   # tabana en yakın önce

sira = 0
for n in nesneler:
    ad = f"{n['renk']} {n['sinif']} ({n['xy'][0]:.0f}, {n['xy'][1]:.0f})"
    plan = acilara_cevir(ara_noktalar(n))
    u, v = round(n["merkez"][0]), round(n["merkez"][1])
    if plan is None:
        print(f"  ULAŞILAMAZ: {ad}, tabana {math.hypot(*n['xy']):.0f} mm")
        cv2.drawMarker(resim, (u, v), (0, 0, 255), cv2.MARKER_TILTED_CROSS, 40, 4)
        continue
    sira += 1
    print(f"{sira}. {ad} -> {n['sinif']} kutusu")
    for adim, acilar in plan:
        print(f"     {adim:7s} " + "  ".join(f"{a:6.1f}" for a in acilar))
    cv2.putText(resim, str(sira), (u - 10, v + 10), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
print(f"{sira} nesne alınacak, {len(nesneler) - sira} ulaşılamaz")
cv2.imwrite(os.path.join(GORUNTULER, "gorev_plani.png"), resim)