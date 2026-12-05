
"""Robot Kol 2 - kolun geometrisi ve ileri kinematiği.
Sadece sayı alır, sayı döndürür (ekran, seri port, kamera yok).

Koordinatlar mm, yan düzlemde: x = ileri (taban açısı 0 iken), z = masadan yükseklik.
Nokta numaraları kol_eklemleri.png'deki gibi; V = tahrik kolunun ucu, R = ön kolun arka ucu.
"""
import math

# Çubuk uzunlukları: delik merkezinden delik merkezine (mm)
L = {
    "1-5": 80,                          # üst kol (kanal 2)                 - STL ~80, evde ölç
    "1-V": 35,                          # tahrik kolu (kanal 1)             - STL 34.97
    "V-R": 80,                          # tahrik çubuğu                     - STL link 80.00
    "R-5": 35, "5-7": 80,               # ön kol, R-5-7 düz                 - STL 35.00 / 80.00
    "2-3": 85,                          # pasif çubuk                       - evde ölç
    "3-4": 47, "3-5": 40, "4-5": 20,    # üçgen bağlantı                    - STL 46.5 / 40.0 / 20.5
    "4-6": 80,                          # pasif üst çubuk                   - STL link 80.00
    "6-7": 23,                          # kıskaç tablası                    - evde ölç
}

P1 = (0.0, 61.0)                        # servo ekseni: tabanın dönme ekseninde, masadan 61 mm
_YON_2 = math.atan2(17.23, -36.1)       # 1'den 2'ye yön: geri ve biraz yukarı (~154.5°)
P2 = (P1[0] + 40 * math.cos(_YON_2), P1[1] + 40 * math.sin(_YON_2))   # sabit pim

def _polar(r, aci_deg):
    """Uzunluk ve açıdan (x, z) farkı: açı yataydan, saat yönünün tersine."""
    a = math.radians(aci_deg)
    return (r * math.cos(a), r * math.sin(a))


def _cember(a, r, b, s):
    """a merkezli r ve b merkezli s yarıçaplı çemberlerin kesişimi.
    İki çözümden a->b yönüne göre SOLDAKİNİ verir; kesişmiyorsa None."""
    vx, vz = b[0] - a[0], b[1] - a[1]
    d = math.hypot(vx, vz)
    if d < 1e-9 or d > r + s or d < abs(r - s):
        return None
    ux, uz = vx / d, vz / d                 # a'dan b'ye birim vektör
    t = (r * r - s * s + d * d) / (2 * d)   # a'dan kesişim çizgisine uzaklık
    h = math.sqrt(max(0.0, r * r - t * t))  # o çizgi üstünde yukarı/aşağı yarı yükseklik
    cx, cz = a[0] + ux * t, a[1] + uz * t
    return (cx - h * uz, cz + h * ux)

def ileri(ust_deg, tahrik_deg):
    """Model açılarından kolun bütün noktaları: {ad: (x, z)}. Kol kurulamıyorsa None.
    ust_deg    = 1->5 üst kolun yatayla açısı (kanal 2)
    tahrik_deg = 1->V tahrik kolunun yatayla açısı (kanal 1)"""
    p = {1: P1, 2: P2}
    u = _polar(L["1-5"], ust_deg)
    p[5] = (P1[0] + u[0], P1[1] + u[1])
    v = _polar(L["1-V"], tahrik_deg)
    p["V"] = (P1[0] + v[0], P1[1] + v[1])
    p["R"] = (p[5][0] + v[0], p[5][1] + v[1])      # paralelkenar: 5->R, 1->V ile aynı vektör
    on = _polar(L["5-7"], tahrik_deg + 180)          # ön kol R-5-7 düz: uç, R'nin tam tersinde
    p[7] = (p[5][0] + on[0], p[5][1] + on[1])
    p[3] = _cember(p[2], L["2-3"], p[5], L["3-5"])
    p[4] = _cember(p[3], L["3-4"], p[5], L["4-5"]) if p[3] else None
    p[6] = _cember(p[4], L["4-6"], p[7], L["6-7"]) if p[4] else None
    if p[3] is None or p[4] is None or p[6] is None:
        return None
    return p

# Kıskaç: kıskaç kapalı ve tabla yatayken 7'den tutma noktası M'ye (eski projedeki ölçüm)
KISKAC_ILERI = 47.5                       # tabla boyunca ileri (mm)
KISKAC_DUSEY = -37.0                      # tablaya dik, aşağı (mm)
_TABLA_YATAY = math.atan2(17.23, 10.16)   # tabla yatayken 7->6 yönü (~59.5°) - VARSAYIM, 6. adımda ölç


def tabla_egimi(p):
    """Kıskaç tablasının yataydan eğimi (derece, + = ön uç yukarı). p = ileri() sonucu."""
    yon = math.atan2(p[6][1] - p[7][1], p[6][0] - p[7][0])
    return math.degrees(yon - _TABLA_YATAY)


def tutma_noktasi(ust_deg, tahrik_deg):
    """Kıskaç kapalıyken parmakların arasındaki M noktası (x, z); kol kurulamıyorsa None."""
    p = ileri(ust_deg, tahrik_deg)
    if p is None:
        return None
    a = math.radians(tabla_egimi(p))
    c, s = math.cos(a), math.sin(a)
    return (p[7][0] + c * KISKAC_ILERI - s * KISKAC_DUSEY,
            p[7][1] + s * KISKAC_ILERI + c * KISKAC_DUSEY)