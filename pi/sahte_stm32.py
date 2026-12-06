"""Sahte STM32: gerçek kartın seri protokolünü taklit eder (kol yanımızda değilken test için).
Linux sözde terminali (pty) açar ve adını yazar; Kol("/dev/pts/N") ona bağlanır."""
import os
import time
import tty

ACI_MIN = [5.0, 50.0, 55.0, 25.0]      # stm32 kol.c ile aynı: taban, omuz, dirsek, kiskac
ACI_MAX = [175.0, 145.0, 110.0, 85.0]
EV = [90.0, 90.0, 75.0, 65.0]
SABIT_AD = "/tmp/sahte_stm32"


def m_ayristir(satir):
    """'M,a,b,c,d[,ms]' -> (açılar, ms); bozuksa None."""
    parca = satir.split(",")
    if parca[0] != "M" or len(parca) not in (5, 6):
        return None
    try:
        acilar = [float(p) for p in parca[1:5]]
        ms = int(parca[5]) if len(parca) == 6 else 1000
    except ValueError:
        return None
    return (acilar, ms) if 0 <= ms <= 60000 else None


def cevapla(satir, simdiki):
    if satir == "P":
        return "PONG"
    if satir == "S":
        return "S," + ",".join(str(int(a + 0.5)) for a in simdiki)
    if satir == "X":
        return "OK"
    if satir == "H":
        satir = "M," + ",".join(map(str, EV)) + ",2000"
    if satir.startswith("M"):
        m = m_ayristir(satir)
        if m is None:
            return "ERR,FORMAT"
        acilar, ms = m
        if not all(lo <= a <= hi for a, lo, hi in zip(acilar, ACI_MIN, ACI_MAX)):
            return "ERR,RANGE"
        time.sleep(ms / 1000)              # gerçek kart da hareket bitene kadar cevap vermez
        simdiki[:] = acilar
        return "OK"
    return "ERR,UNKNOWN"

def main():
    ana, uydu = os.openpty()
    tty.setraw(uydu)
    if os.path.lexists(SABIT_AD):
        os.remove(SABIT_AD)
    os.symlink(os.ttyname(uydu), SABIT_AD)        # adı her seferinde değişen porta sabit bir kısayol
    print("sahte STM32 portu:", os.ttyname(uydu), "=", SABIT_AD, flush=True)
    simdiki = list(EV)
    tampon = b""
    while True:
        tampon += os.read(ana, 64)
        while b"\n" in tampon:
            satir, tampon = tampon.split(b"\n", 1)
            cevap = cevapla(satir.decode(errors="replace").strip(), simdiki)
            print(f"<- {satir.decode().strip():28s} -> {cevap}", flush=True)
            os.write(ana, (cevap + "\n").encode())


if __name__ == "__main__":
    main()