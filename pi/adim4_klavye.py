"""Adım 4a: klavyeyle kol kumandası (kalibrasyon aracı).
Pi'de:  python3 adim4_klavye.py                    (gerçek kol, /dev/ttyAMA0)
PC'de:  python3 sahte_stm32.py   ve başka terminalde   python3 adim4_klavye.py /tmp/sahte_stm32"""
import curses
import csv
from datetime import datetime
import locale
import os
import sys

from kol_seri import Kol, KolHatasi
import kinematik as k
from servo_esleme import servodan_modele

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyAMA0"
ADLAR = ("taban", "omuz", "dirsek", "kiskac")
ESC = 27
TUSLAR = {"q": (0, +1), "a": (0, -1),       # taban
          "w": (1, +1), "s": (1, -1),       # omuz
          "e": (2, +1), "d": (2, -1),       # dirsek
          "r": (3, +1), "f": (3, -1)}       # kıskaç
ACI_MIN = [5.0, 50.0, 55.0, 25.0]           # stm32 kol.c ile aynı (6a'da yenilenecek)
ACI_MAX = [175.0, 145.0, 110.0, 85.0]
HAREKET_MS = 200                            # bir tuş = 200 ms'lik küçük hareket
KAYIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duruslar.csv")
BASLIK = ["zaman", "taban", "omuz", "dirsek", "kiskac",
          "m_taban", "m_ust", "m_tahrik", "x", "y", "z"]


def durus_kaydet(acilar):
    """Şu anki duruşu duruslar.csv'nin sonuna bir satır olarak ekle."""
    yeni_dosya = not os.path.exists(KAYIT)
    model = servodan_modele(acilar)
    m = k.tutma_noktasi_3b(*model[:3])
    xyz = [round(v, 1) for v in m] if m else ["", "", ""]
    with open(KAYIT, "a", newline="", encoding="utf-8") as f:
        yazici = csv.writer(f)
        if yeni_dosya:
            yazici.writerow(BASLIK)
        yazici.writerow([datetime.now().strftime("%H:%M:%S"), *acilar,
                         *(round(a, 1) for a in model[:3]), *xyz])


def ciz(ekran, acilar, adim, mesaj):
    """Ekranı baştan çiz: başlık, 4 servo açısı ve sınırları, tuşlar, uyarı, son mesaj."""
    ekran.erase()
    model = servodan_modele(acilar)
    m = k.tutma_noktasi_3b(*model[:3])
    konum = f"x {m[0]:6.1f}  y {m[1]:6.1f}  z {m[2]:6.1f} mm" if m else "kol bu açılarda kurulamıyor!"
    ekran.addstr(2, 40, f"model: taban {model[0]:6.1f}°  üst {model[1]:6.1f}°  tahrik {model[2]:6.1f}°")
    ekran.addstr(3, 40, f"kıskaç M: {konum}")
    ekran.addstr(4, 40, "(eşleme VARSAYIM: 6a'da ölçülecek)")
    ekran.addstr(0, 0, "Robot Kol 2 - klavye kumandası          ESC: çıkış")
    for i, (ad, aci) in enumerate(zip(ADLAR, acilar)):
        ekran.addstr(2 + i, 2, f"{ad:<7} {aci:6.1f}°    [{ACI_MIN[i]:.0f} - {ACI_MAX[i]:.0f}]")
    ekran.addstr(7, 0, f"Q/A taban  W/S omuz  E/D dirsek  R/F kıskaç   1/5 adım: {adim}°   H eve   X gevşet   K kaydet")
    ekran.addstr(8, 0, "Servo zorlanıyor, ses yapıyor ya da ısınıyorsa: X'e bas ya da FİŞİ ÇEK", curses.A_BOLD)
    ekran.addstr(10, 0, mesaj)
    ekran.refresh()


def ana(ekran):
    kol = Kol(PORT)
    acilar = [float(a) for a in kol.durum()]      # kolun şu anki yerinden başla
    adim = 1
    kayit = 0
    mesaj = f"bağlandı: {PORT}"
    while True:
        ciz(ekran, acilar, adim, mesaj)
        tus = ekran.getch()                       # bir tuşa basılana kadar bekler
        if tus == ESC:
            break
        harf = chr(tus).lower() if 0 <= tus < 256 else ""
        try:
            if harf in ("1", "5"):
                adim = int(harf)
                mesaj = f"adım boyu: {adim}°"
            elif harf in TUSLAR:
                i, yon = TUSLAR[harf]
                yeni = list(acilar)
                yeni[i] = min(max(acilar[i] + yon * adim, ACI_MIN[i]), ACI_MAX[i])
                if yeni == acilar:
                    mesaj = f"{ADLAR[i]} sınırda: {acilar[i]:.0f}°"
                else:
                    kol.git(yeni, HAREKET_MS)
                    acilar = yeni
                    mesaj = f"{ADLAR[i]} -> {acilar[i]:.1f}°"
            elif harf == "h":
                kol.eve()
                acilar = [float(a) for a in kol.durum()]
                mesaj = "eve gidildi"
            elif harf == "k":
                durus_kaydet(acilar)
                kayit += 1
                mesaj = f"duruş {kayit} kaydedildi -> duruslar.csv"
            elif harf == "x":
                kol.birak()
                mesaj = "servolar gevşetildi: kolu elle ev duruşuna yakın tut, sonra H'ye bas"
        except KolHatasi as hata:
            mesaj = f"HATA: {hata}"
        curses.flushinp()                         # hareket sürerken basılan tuşları at
    kol.kapat()


if __name__ == "__main__":
    locale.setlocale(locale.LC_ALL, "")           # Türkçe harfler doğru görünsün
    os.environ.setdefault("ESCDELAY", "25")       # ESC'ye basınca 1 s bekleme
    curses.wrapper(ana)