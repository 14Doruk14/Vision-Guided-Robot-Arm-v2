"""Adım 13b P2: eğitilmiş PPO'yu rastgele ajanla aynı 100 bölümde sına."""
import os

import numpy as np
from stable_baselines3 import PPO

from kol_ortam import KolOrtam

KLASOR = os.path.dirname(os.path.abspath(__file__))
model = PPO.load(os.path.join(KLASOR, "kol_ppo"))   # .zip uzantısını kendisi ekler

ortam = KolOrtam()
basari_sayisi = 0
son_mesafeler, toplam_oduller, adim_sayilari = [], [], []

for bolum in range(100):
    gozlem, _ = ortam.reset(seed=bolum)      # rastgele ajanla AYNI hedef/başlangıç
    toplam, adim, bitti = 0.0, 0, False
    while not bitti:
        eylem, _ = model.predict(gozlem, deterministic=True)
        gozlem, odul, basari, sure_doldu, bilgi = ortam.step(eylem)
        toplam += odul
        adim += 1
        bitti = basari or sure_doldu
    basari_sayisi += bilgi["basari"]
    son_mesafeler.append(bilgi["mesafe"])
    toplam_oduller.append(toplam)
    adim_sayilari.append(adim)

print(f"Başarı: {basari_sayisi}/100   (rastgele: 0/100)")
print(f"Ortalama son mesafe: {np.mean(son_mesafeler):.1f} mm   (rastgele: 156.6)")
print(f"Ortalama toplam ödül: {np.mean(toplam_oduller):.2f}   (rastgele: -1.87)")
print(f"Ortalama adım: {np.mean(adim_sayilari):.0f} / 200")