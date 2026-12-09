"""Robot Kol 2 - görev planı (adım 11). Saf fonksiyonlar: nesne bilgisi alır, ara nokta / açı listesi döndürür."""
from kinematik import ters_3b

TAHTA_KALINLIK = 3.0                                          # mm
Z_GUVENLI = 70.0                                              # nesnelerin üstünden geçiş yüksekliği
Z_BIRAK = 60.0                                                # kutunun üstünde bırakma yüksekliği
KUTU = {"kup": (80.0, -140.0), "silindir": (80.0, 140.0)}     # VARSAYIM: tahtanın iki yanı, tahtaya binmesin
KISKAC_ACIK, KISKAC_KAPALI = 85.0, 25.0                       # VARSAYIM: 6b'de açıklık (mm) ile eşle


def ara_noktalar(nesne):
    """Nesneyi alıp kutusuna bırakmak için sıralı [(ad, (x, y, z), kıskaç açısı)] listesi."""
    x, y = nesne["xy"]
    z_tut = TAHTA_KALINLIK + nesne["h"] / 2                   # nesnenin ortasından tut
    kx, ky = KUTU[nesne["sinif"]]
    return [
        ("ustune", (x, y, Z_GUVENLI), KISKAC_ACIK),
        ("in", (x, y, z_tut), KISKAC_ACIK),
        ("kapat", (x, y, z_tut), KISKAC_KAPALI),
        ("kaldir", (x, y, Z_GUVENLI), KISKAC_KAPALI),
        ("kutuya", (kx, ky, Z_BIRAK), KISKAC_KAPALI),
        ("birak", (kx, ky, Z_BIRAK), KISKAC_ACIK),
    ]


def acilara_cevir(noktalar):
    """Ara noktaları [(ad, (taban, ust, tahrik, kiskac))] listesine çevirir; biri bile ulaşılamıyorsa None."""
    sonuc = []
    for ad, (x, y, z), kiskac in noktalar:
        a = ters_3b(x, y, z)
        if a is None:
            return None
        sonuc.append((ad, a + (kiskac,)))
    return sonuc