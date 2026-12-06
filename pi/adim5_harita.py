"""5d: hangi açı çiftlerinde kol kurulabiliyor, kıskaç nerelere ulaşabiliyor? (PC'de çalışır)"""
import matplotlib.pyplot as plt
import kinematik as k

USTLER = range(30, 151)          # 1° adımla
TAHRIKLER = range(120, 241)

gecerli = []                     # satır = tahrik, sütun = üst kol; 1 = kurulabiliyor
noktalar = []                    # kurulabilen duruşlardaki M noktaları
for t in TAHRIKLER:
    satir = []
    for u in USTLER:
        m = k.tutma_noktasi(u, t)
        satir.append(0 if m is None else 1)
        if m is not None:
            noktalar.append(m)
    gecerli.append(satir)

toplam = len(USTLER) * len(TAHRIKLER)
print(f"{toplam} duruştan {len(noktalar)} tanesi kurulabiliyor (%{100 * len(noktalar) / toplam:.0f})")

fig, (sol, sag) = plt.subplots(1, 2, figsize=(13, 5.5))
sol.imshow(gecerli, origin="lower", cmap="RdYlGn", extent=(30, 150, 120, 240))
sol.set_xlabel("üst kol açısı (°)"); sol.set_ylabel("tahrik açısı (°)")
sol.set_title("Yeşil: kol kurulabiliyor, kırmızı: kurulamıyor")
xs, zs = zip(*noktalar)
sag.scatter(xs, zs, s=2)
sag.axhline(0, color="brown"); sag.set_aspect("equal"); sag.grid(alpha=0.3)
sag.set_xlabel("x (mm)"); sag.set_ylabel("z (mm)")
sag.set_title("Kıskacın ulaşabildiği noktalar (M)")
plt.tight_layout()
plt.show()