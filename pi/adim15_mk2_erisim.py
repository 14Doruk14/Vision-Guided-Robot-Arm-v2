"""Adım 15 ön çalışma: EEZYbotARM MK1 ve MK2 erişim haritası (rover için).
Soru: kol rover'ın üstüne konunca yerdeki nesneye uzanabilir mi?

Model (easyEEZYbotARM kinematic_model.py ile aynı, iki kol için de):
  omuz = (0, L1);  5 = omuz + L2∠q2;  7 = 5 + L3∠(q2+q3);  uç = 7 + (L4, 0)
  Paralelkenar sayesinde kıskaç hep yatay. q2 ve q3 sınırları kütüphanedeki deney sonucu.
Uzunluklar MK2 STL'lerinden ölçüldü (adım 15 notu): 135.1 / 147.0, L1 ve L4 kütüphaneden.
VARSAYIM: kıskacın tutma noktası 7'nin yüksekliğinde (dikey ofset 0) - montajdan sonra ölç.
"""
import math
import os
import matplotlib.pyplot as plt

KOLLAR = {
    "MK1": dict(L1=61, L2=80, L3=80, L4=57, renk="tab:blue"),
    "MK2": dict(L1=92, L2=135.1, L3=147.0, L4=87, renk="tab:orange"),
}
Q2_ARALIK = (39, 120)                      # üst kol açısı, yataydan (derece)
NESNE_YARI_YUKSEKLIK = 10                  # 20 mm küpün ortası yerden 10 mm yukarıda
ON_KENARLAR = (80, 100, 120, 150)          # kol ekseninden şasinin ön kenarına (mm)


def q3_sinir(q2):
    """Ön kolun üst kola göre açı sınırları (kütüphanedeki deneysel doğrular)."""
    return (-0.6755 * q2) - 70.768, (-0.7165 * q2) - 13.144


def uc_noktasi(kol, q2, q3):
    """Kıskaç ucunun (r, z) konumu; r = taban ekseninden yatay uzaklık, z = taban altından."""
    a2, a23 = math.radians(q2), math.radians(q2 + q3)
    r = kol["L2"] * math.cos(a2) + kol["L3"] * math.cos(a23) + kol["L4"]
    z = kol["L1"] + kol["L2"] * math.sin(a2) + kol["L3"] * math.sin(a23)
    return r, z


def erisim(kol, adim=0.5):
    """Sınırlar içindeki bütün duruşların uç noktaları."""
    noktalar = []
    q2 = Q2_ARALIK[0]
    while q2 <= Q2_ARALIK[1]:
        lo, hi = q3_sinir(q2)
        q3 = lo
        while q3 <= hi:
            noktalar.append(uc_noktasi(kol, q2, q3))
            q3 += adim
        q2 += adim
    return noktalar


def en_dusuk_z(noktalar, r_min):
    """r >= r_min olan noktalar içinde en düşük z (şasinin önünden ne kadar aşağı inebilir)."""
    zs = [z for r, z in noktalar if r >= r_min]
    return min(zs) if zs else None


if __name__ == "__main__":
    sonuc = {ad: erisim(kol) for ad, kol in KOLLAR.items()}

    print("Kol tabanı yerden en fazla kaç mm yükseğe konabilir ki yerdeki 20 mm küpe uzanabilsin?")
    print(f"{'ön kenar':>10} | " + " | ".join(f"{ad:>7}" for ad in KOLLAR))
    for d in ON_KENARLAR:
        satir = []
        for ad in KOLLAR:
            z = en_dusuk_z(sonuc[ad], d + 15)          # nesne ön kenardan 15 mm ileride
            h = NESNE_YARI_YUKSEKLIK - z if z is not None else None
            satir.append(f"{h:7.0f}" if h is not None and h > 0 else "   yok ")
        print(f"{d:>7} mm | " + " | ".join(satir))
    for ad, n in sonuc.items():
        rs, zs = zip(*n)
        print(f"{ad}: r {min(rs):.0f}..{max(rs):.0f} mm, z {min(zs):.0f}..{max(zs):.0f} mm")

    # Kıskaç 7'nin altına sarkarsa (MK1'de ölçülen 37 mm) haritanın tamamı o kadar aşağı kayar.
    print("\nMK2, ön kenar 100 mm: tutma noktası 7'nin kaç mm altında olursa taban yerden en fazla kaç mm yükseğe konabilir?")
    z0 = en_dusuk_z(sonuc["MK2"], 115)
    for dusus in (0, 30, 60, 90):
        h = NESNE_YARI_YUKSEKLIK - (z0 - dusus)
        print(f"  düşüş {dusus:3d} mm -> " + (f"taban yerden en fazla {h:.0f} mm" if h > 0 else
              f"yerdeki küpe ulaşamaz (küp en az {-h:.0f} mm yükseltide olmalı)"))

    fig, ax = plt.subplots(figsize=(10, 6.5))
    for ad, n in sonuc.items():
        rs, zs = zip(*n)
        ax.scatter(rs, zs, s=1, color=KOLLAR[ad]["renk"], alpha=0.35, label=f"{ad} uç noktası")
        k = KOLLAR[ad]
        ax.plot([0, 0], [0, k["L1"]], color=k["renk"], lw=3)
    ax.axhline(0, color="k", lw=1)
    ax.text(5, 4, "kol tabanının altı (z = 0)", fontsize=8)
    for d in ON_KENARLAR:
        ax.axvline(d, color="gray", ls=":", lw=0.8)
        ax.text(d + 2, 15, f"ön kenar {d}", rotation=90, fontsize=7, color="gray")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.set_xlabel("taban ekseninden ileri uzaklık r (mm)")
    ax.set_ylabel("yükseklik z (mm), kol tabanının altından")
    ax.set_title("EEZYbotARM erişim alanı: MK1 vs MK2 (kıskaç yatay)")
    ax.legend(markerscale=8, loc="upper right")
    cikti = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "goruntuler", "mk2_erisim.png")
    plt.tight_layout()
    plt.savefig(cikti, dpi=130)
    print("kaydedildi:", os.path.normpath(cikti))
