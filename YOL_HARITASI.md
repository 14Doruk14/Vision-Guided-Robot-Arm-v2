# Robot Kol 2 – Yol Haritası

Görev: Satranç tahtasındaki küp ve silindirleri kamerayla bul, sınıflandır, robot kolla ayrı kutulara koy.

```
Kamera ──► Pi 5 (Python) ──UART──► STM32 (C) ──I2C──► PCA9685 ──► 4 servo
           görüntü, kinematik,      komut, sınır,
           görev planı              yumuşak hareket
```

Çalışma biçimi: Her adım ayrı dosya, küçük parçalar. Önce fikir, sonra kod. Kullanıcı yazar,
Claude kontrol eder. Çalışmadan sonraki adıma geçilmez.

Durum işaretleri: ✅ bitti · 👉 şu an · ⬜ sırada

---

## STM32 tarafı (C, STM32CubeIDE) – `stm32/`

### 1. Tek servo
- ✅ **1a** CubeIDE projesi: HSE kristal, 168 MHz, SWD, I2C1 400 kHz (PB6 SCL / PB9 SDA)
- ⏭️ **1b** I2C taraması: atlandı (1c'deki PRESCALE geri okuma aynı işi gördü)
- ✅ **1c** PCA9685'i uyandır, 50 Hz'e ayarla (prescale = 25 MHz / (4096 × 50) − 1 ≈ 121), geri okuyunca yeşil LED
- ✅ **1d** Kanal 0'a darbe gönder (0,5–2,5 ms ↔ 102–512 adım) → servo döndü (28.11)

### 2. Dört servo + yumuşak hareket
- ✅ **2a** `pca9685.c/.h` modülü (kanal başlangıcı = 0x06 + 4·kanal), hata kontrollü, kartta denendi (28.11)
- ✅ **2b** Açı → darbe, eklem sınırları (taban / omuz / dirsek / kıskaç), `kol.c/.h`, sınır dışı reddedilir, kartta 4 servo denendi (28.11)
- ✅ **2c** Rampa: tüm eklemler aynı anda, sarsılmadan hedefe varır (smoothstep, 20 ms adım, kol_baslat/kol_git, 3000 ms uygun) (28.11)

### 3. UART komutları (STM32 ↔ Pi)
- ✅ **3a** USART2 (PA2 TX / PA3 RX, 115200), ilk cevap: `PONG` (28.11: Pi /dev/ttyAMA0 ↔ PA2/PA3, PONG geldi)
- 👉 **3b** Satır okuma (DMA)
- ⬜ **3c** Komutlar: `M,taban,omuz,dirsek,kiskac[,ms]` · `H` · `S` · `X` + hata cevapları
- ⬜ **3d** Pi tarafı: `kol_seri.py` (Python, pyserial)

---

## Raspberry Pi tarafı (Python) – `pi/`

### 4. Klavyeyle kol kumandası
- ⬜ **4a** Tuşlarla eklem oynatma
- ⬜ **4b** Duruş kaydetme (sonraki ölçümler için araç)

### 5. Geometri + ileri kinematik (PC'de de çalışır)
- ⬜ **5a** Kolun ölçüleri, kağıt üzerinde çizim
- ⬜ **5b** Paralel çubuklu mekanizma: açılardan tüm noktalar
- ⬜ **5c** Uç noktası + kıskaç tutma noktası
- ⬜ **5d** Çizimle doğrulama, geçersiz ("kapanmayan") bölgeler

### 6. Kalibrasyon
- ⬜ **6a** Servo açısı ↔ model açısı eşlemesi
- ⬜ **6b** Kıskaç açısı ↔ açıklık (mm)
- ⬜ **6c** Taban sıfırı, tabla eğimi

### 7. Ters kinematik
- ⬜ **7a** "Şu noktaya hangi açılarla?" (x, z düzleminde)
- ⬜ **7b** Taban açısı ile 3B (x, y, z)
- ⬜ **7c** Ulaşılabilirlik, geçersiz bölgeden kaçınma, gerçek kolda test

Kural (5 ve 7): fonksiyonlar sadece sayı alır, sayı döndürür (ekran, seri port, kamera yok).
Böylece hem düz program hem ROS düğümü hem RL simülasyonu aynı kodu kullanır.

### 8. Kamera (Camera Module 3)
- ⬜ **8a** picamera2 ile görüntü, çözünürlük
- ⬜ **8b** Odak, pozlama ve beyaz dengesi kilidi

### 9. Homografi (piksel → mm)
- ⬜ **9a** Boş tahtadan köşe bulma (`findChessboardCorners`)
- ⬜ **9b** Piksel ↔ tahta mm dönüşümü, doğrulama

### 10. Küp / silindir tespiti
- ⬜ **10a** Nesneleri tahtadan ayırma (arka plan farkı / HSV)
- ⬜ **10b** Kontur, alan, merkez
- ⬜ **10c** Sınıflandırma: dairesellik 4πA/P² (daire ≈ 0,9+, kare ≈ 0,78)

### 11. Görev
- ⬜ **11a** Bul → git → al → kaldır → kutuya bırak
- ⬜ **11b** Hata durumları (ulaşılamayan, alınamayan nesne)
- ⬜ **11c** Uçtan uca test, başarı oranı ölçümü

---

## Ek katmanlar

### 12. ROS 2 (Pi'de Docker / PC)
- ⬜ **12a** Kol sürücü düğümü: komut → UART, servo açıları → **tüm** `/joint_states`
  (pasif çubuk açıları bizim ileri kinematikten; URDF'te mimic yok, kapalı zinciri biz çözüyoruz)
- ⬜ **12b** URDF + RViz: gerçek kolla birebir hareket eden model, bulunan nesneler işaretçi olarak
- ⬜ **12c** IK servisi (adım 7 modülünü içe aktarır) + kamera ve tespit düğümleri, TF ağacı
- ⬜ **12d** `al_birak` action sunucusu, launch dosyası, rosbag ile kayıt

### 13. Reinforcement Learning deneyi (PC, donanım gerekmez; adım 5'ten sonra yapılabilir)
- ⬜ **13a** Gymnasium ortamı (önce kendi ileri kinematiğimizle, istenirse MuJoCo)
  - Gözlem: hedef (x, y, z), eklem açıları, uç–hedef farkı
  - Eylem: Δtaban, Δomuz, Δdirsek (adım başına ±3°)
  - Ödül: yaklaşınca +, 3 mm altında bonus, sınır / geçersiz bölgede ceza
- ⬜ **13b** PPO eğitimi (stable-baselines3), öğrenme eğrisi (TensorBoard)
- ⬜ **13c** RL vs IK karşılaştırması (500 hedef): doğruluk (mm), başarı oranı, süre,
  ulaşılamayan hedefte davranış, yol düzgünlüğü, kalibrasyon gürültüsüne dayanıklılık;
  isteğe bağlı birkaç hedef gerçek kolda

---

## Takvim (27.11.2026'dan itibaren, ~26 hafta)

| Dönem | Süre | Adımlar | Sonunda |
|---|---|---|---|
| Bu dönem | 6,5 hafta | 1–7 (STM32, kumanda, kinematik, kalibrasyon, IK) + yedek pay | "Şu noktaya git" deyince kol gidiyor |
| Ara (kol evde, her şey var) | 4 hafta | 8–11 (kamera, homografi, tespit, görev); hafif tempo | Kol tahtayı kendi kendine temizliyor |
| Yeni dönem | 16 hafta | 12 ROS 2 → 13 RL → hocanın eklemeleri → rapor, testler, sunum | Proje teslimi |

Hocayla bu dönem içinde bir kez planı konuş (beklenti, ara rapor, ROS/RL kabulü).

---

## Sonra bakılacaklar (planda yok)
- MoveIt kinematik eklentisi (C++), çarpışma kontrollü yol planlama

---

Toplam: 13 adım, yaklaşık 40 parça.

---

## Notlar
- Eklem isimleri yanıltıcı (eski projeden): kanal 2 "DIRSEK" aslında **üst kolu (1→5)** öne/arkaya yatırır,
  kanal 1 "OMUZ" tahrik çubuğuyla **ön kolu (5→7)** yukarı/aşağı eğer. Resim: `kol_eklemleri.png`.
  5a'da enum'u `UST_KOL` / `ON_KOL` olarak yeniden adlandır (sınır tablosu dahil).
- Adım 3'te: `kol_git`'e en yüksek hız sınırı (ör. 30°/s) → süre mesafeye göre kendiliğinden uzar.
