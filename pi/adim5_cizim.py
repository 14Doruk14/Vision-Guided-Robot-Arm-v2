
"""5d: kolu çizer; iki kaydırıcıyla açıları değiştirince kol canlı hareket eder (PC'de çalışır)."""
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import kinematik as k

# (nokta, nokta, renk): hangi noktalar arasına çubuk çizilecek
CUBUKLAR = [(1, 5, "red"), (5, 7, "blue"), ("R", 5, "blue"), (1, "V", "green"),
            ("V", "R", "gray"), (2, 3, "gray"), (3, 4, "orange"), (4, 5, "orange"),
            (3, 5, "orange"), (4, 6, "gray"), (6, 7, "purple")]


def ciz(ax, ust, tahrik):
    ax.clear()
    ax.set_xlim(-120, 200); ax.set_ylim(0, 220); ax.set_aspect("equal"); ax.grid(alpha=0.3)
    p = k.ileri(ust, tahrik)
    if p is None:
        ax.set_title(f"üst {ust:.0f}°  tahrik {tahrik:.0f}°: KURULAMIYOR", color="red")
        return
    for a, b, renk in CUBUKLAR:
        ax.plot([p[a][0], p[b][0]], [p[a][1], p[b][1]], color=renk, lw=4, solid_capstyle="round")
    for ad, (x, z) in p.items():
        ax.annotate(str(ad), (x, z), xytext=(4, 4), textcoords="offset points")
    m = k.tutma_noktasi(ust, tahrik)
    ax.plot([p[7][0], m[0]], [p[7][1], m[1]], "k--")   # 7'den kıskacın tuttuğu yere
    ax.plot(*m, "k*", ms=14)
    ax.set_title(f"üst {ust:.0f}°  tahrik {tahrik:.0f}°  tabla {k.tabla_egimi(p):+.1f}°"
                 f"  M=({m[0]:.0f}, {m[1]:.0f}) mm")


fig = plt.figure(figsize=(9, 8))
ax = fig.add_axes([0.08, 0.2, 0.88, 0.75])
s_ust = Slider(fig.add_axes([0.15, 0.09, 0.7, 0.03]), "üst kol", 30, 150, valinit=90)
s_tahrik = Slider(fig.add_axes([0.15, 0.04, 0.7, 0.03]), "tahrik", 120, 240, valinit=180)


def guncelle(_):
    ciz(ax, s_ust.val, s_tahrik.val)
    fig.canvas.draw_idle()


s_ust.on_changed(guncelle)
s_tahrik.on_changed(guncelle)
guncelle(None)
plt.show()