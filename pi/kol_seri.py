"""Robot Kol 2 - Pi tarafı: STM32 ile seri porttan satır satır konuşur.

Protokol (stm32/Core/Src/main.c):
  P -> PONG     M,taban,omuz,dirsek,kiskac[,ms] -> OK (hareket BİTİNCE)
  H -> OK (eve, 2 s)     S -> S,a,b,c,d     X -> OK (servolar gevşer)
  Hata: ERR,FORMAT / ERR,RANGE / ERR,UNKNOWN
"""
import serial


class KolHatasi(Exception):
    """STM32 ERR,... dedi ya da süresinde cevap vermedi."""


class Kol:
    def __init__(self, port="/dev/ttyAMA0", hiz=115200):
        self.seri = serial.Serial(port, hiz, timeout=1.0)
        self.seri.reset_input_buffer()

    def komut(self, satir, bekle=1.0):
        """Bir satır gönderir, bir satır cevap bekler (en çok `bekle` saniye)."""
        self.seri.reset_input_buffer()
        self.seri.write((satir + "\n").encode())
        self.seri.timeout = bekle
        cevap = self.seri.readline().decode(errors="replace").strip()
        if not cevap:
            raise KolHatasi(f"{satir!r}: {bekle} s içinde cevap yok")
        if cevap.startswith("ERR"):
            raise KolHatasi(f"{satir!r}: {cevap}")
        return cevap

    def ping(self):
        return self.komut("P") == "PONG"

    def git(self, acilar, sure_ms=1000):
        """Servo açılarına (taban, omuz, dirsek, kiskac; derece) sure_ms'de git; hareket bitince döner."""
        satir = "M," + ",".join(f"{a:.1f}" for a in acilar) + f",{int(sure_ms)}"
        self.komut(satir, bekle=sure_ms / 1000 + 1.0)

    def eve(self):
        self.komut("H", bekle=3.0)

    def durum(self):
        """STM32'nin son gönderdiği servo açıları (tam sayı derece)."""
        return [int(v) for v in self.komut("S").split(",")[1:]]

    def birak(self):
        self.komut("X")

    def kapat(self):
        self.seri.close()