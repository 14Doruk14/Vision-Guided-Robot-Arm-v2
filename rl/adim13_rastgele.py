"""Adım 13a P4: rastgele ajan - PPO'yu kıyaslayacağımız taban çizgisi."""
import numpy as np
from kol_ortam import KolOrtam

ortam = KolOrtam()
ortam.action_space.seed(0)          # rastgele eylemler de her çalıştırmada aynı olsun
basari_sayisi = 0
son_mesafeler = []
toplam_oduller = []

for bolum in range(100):
    gozlem, _ = ortam.reset(seed=bolum)     # her bölüm farklı ama tekrarlanabilir hedef/başlangıç
    toplam = 0.0
    bitti = False
    while not bitti:
        eylem = ortam.action_space.sample()  # [-1, 1] aralığında 3 rastgele sayı
        gozlem, odul, basari, sure_doldu, bilgi = ortam.step(eylem)
        toplam += odul
        bitti = basari or sure_doldu
    basari_sayisi += bilgi["basari"]
    son_mesafeler.append(bilgi["mesafe"])
    toplam_oduller.append(toplam)

print(f"Başarı: {basari_sayisi}/100")
print(f"Ortalama son mesafe: {np.mean(son_mesafeler):.1f} mm")
print(f"Ortalama toplam ödül: {np.mean(toplam_oduller):.2f}")