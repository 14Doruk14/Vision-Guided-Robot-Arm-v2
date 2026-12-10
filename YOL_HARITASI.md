# Robot Kol 2 – Yol Haritası

Görev: Satranç tahtasındaki küp ve silindirleri kamerayla bul, sınıflandır, robot kolla ayrı kutulara koy.

```
Kamera ──► Pi 5 (Python) ──UART──► STM32 (C) ──TIM1 PWM──► 4 servo   (29.11: PCA9685 çıkarıldı)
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
- ✅ **3b** Satır okuma (DMA) (28.11: ReceiveToIdle_DMA + HT kapalı, satir_hazir bayrağı, P→PONG, diğer→?satır)
- ✅ **3c** Komutlar: `M,taban,omuz,dirsek,kiskac[,ms]` · `H` · `S` · `X` + hata cevapları (29.11: M→OK/ERR,FORMAT/RANGE, H eve 2 s, S→`S,a,b,c,d` tam sayı, X→PWM 0 servo gevşer, bilinmeyen→ERR,UNKNOWN)
- 🟡 **3d** Pi tarafı: `kol_seri.py` (Python, pyserial): `Kol` sınıfı (komut/ping/git/eve/durum/birak, `KolHatasi`), `sahte_stm32.py` (pty, `/tmp/sahte_stm32`) ile bütün komutlar ve hatalar denendi (06.12). Kalan 🏠: gerçek kartla `/dev/ttyAMA0`

---

## Raspberry Pi tarafı (Python) – `pi/`

### 4. Klavyeyle kol kumandası
- ✅ **4a** Tuşlarla eklem oynatma (10.12: `pi/adim4_klavye.py` curses; P1 iskelet, P2 Q/A W/S E/D R/F, 1/5 adım, sınır sıkıştırma, H eve, X gevşet, `flushinp`, P3 model açıları + kıskaç M (x,y,z) ekranda; sahte STM32 ile denendi, gerçek kolda hafta sonu)
- ⬜ **4b** Duruş kaydetme (sonraki ölçümler için araç)

### 5. Geometri + ileri kinematik (PC'de de çalışır)
- ✅ **5a** Kolun ölçüleri (05.12: STL delik ölçümü + easyEEZYbotARM Mk1 ile doğrulandı; eski 1-5 = 77 ve 1-V = 40 YANLIŞ → **80** ve **35**; evde ölç: 1-5, 2-3, 6-7, P1 yüksekliği, P2 yeri)
- ✅ **5b** `ileri(ust, tahrik)`: 1-V-R-5 **paralelkenar** (35/80/35/80) → ön kol tahrik koluna paralel, R ve 7 doğrudan; pasif zincir 3, 4, 6 `_cember` ile (05.12, 11 çubuk 1e-14 hatayla tutuyor)
- ✅ **5c** `tabla_egimi(p)`, `tutma_noktasi(ust, tahrik)` → kapalı kıskaç M (7'den 47,5 ileri, 37 aşağı, tabla eğimiyle döndürülür; "tabla yatay" 7→6 = 59,5° VARSAYIM, açıklık etkisi 6b'de) (05.12)
- ✅ **5d** `adim5_cizim.py` (kaydırıcılı canlı çizim), `adim5_harita.py`: 14.641 duruşun %86'sı kurulabiliyor; geçersizlik YALNIZ üst kol > 133° (tahrikten bağımsız, paralelkenar sayesinde); M çalışma alanı hilal (05.12)

### 6. Kalibrasyon
- ⬜ **6a** Servo açısı ↔ model açısı eşlemesi
  - ⚠️ 09.12 (11a'da bulundu): geçerli model planının 6 noktasından 4'ü `servo_esleme.py` VARSAYIMI + eski STM32 sınırlarıyla (omuz 50–145, dirsek 55–110) servo sınırı dışına düşüyor (ör. "in" → dirsek 8°). 6a'da: hangi kanal hangi kol (kanal 2 = üst kol), YON/sıfırlar, sonra `kol.c` ACI_MIN/MAX ve `sahte_stm32.py` sınırları yeniden. Simülasyonda görev model açılarıyla yürütülüyor
- ⬜ **6b** Kıskaç açısı ↔ açıklık (mm)
- ⬜ **6c** Taban sıfırı, tabla eğimi

### 7. Ters kinematik
- ✅ **7a** `ters(x, z)`: `_iki_cubuk` kapalı formül (dirsek yukarıda) kaba tahmin + Newton (sayısal Jakobiyen, Cramer, adım ≤ 10°), ort. 3 tur, 0,01 mm; `aci_gecerli` (üst 30–133, tahrik 90–270, KABA → 6a). Gidiş-dönüş 2999/3000. Masada z = 20 mm'de x 50–181 (06.12)
- ✅ **7b** `ters_3b(x, y, z)`: taban = atan2(y, x), r = √(x²+y²), sonra `ters(r, z)`; `tutma_noktasi_3b` sağlaması; `TABAN_ARALIK` −90..+90 (KABA → 6c). Gidiş-dönüş 2000/2000 (06.12)
- ⬜ **7c** Ulaşılabilirlik, geçersiz bölgeden kaçınma, gerçek kolda test
  - Tahta boyutunu gerçek erişime göre seç: model erişimi z 13–35 mm'de r ≈ 58–177 mm (yarım halka); 8×8/25 mm'nin yarısı erişilemez. Öneri **6×4 kare, 25 mm (150×100 mm, A4'e sığar)**, kola yakın kenar ~60 mm; 10 mm payla 6×3. Simülasyon şimdilik 8×8 (06.12); 9–10 kodu parametrik

Kural (5 ve 7): fonksiyonlar sadece sayı alır, sayı döndürür (ekran, seri port, kamera yok).
Böylece hem düz program hem ROS düğümü hem RL simülasyonu aynı kodu kullanır.

### 8. Kamera (Camera Module 3)
- ⬜ **8a** picamera2 ile görüntü, çözünürlük
- ⬜ **8b** Odak, pozlama ve beyaz dengesi kilidi

### 9. Homografi (piksel → mm)
- ✅ **9a** Boş tahtadan köşe bulma (`findChessboardCorners`) — 07.12, Gazebo görüntüsüyle: `pi/homografi.py` `kose_bul()` (+ `cornerSubPix`), `pi/adim9_kose.py`; 49/49 köşe, yan yana aralık 55.07 px (54.98–55.23) → 0.454 mm/px. Nesneli tahtada bulunamıyor (beklenen) → kalibrasyon masa boşken. Görüntüler `goruntuler/` (`goruntu_kaydet` düğümü, `kol_dunya_bos.sdf`). 🏠 gerçek kamerayla tekrar
- ✅ **9b** Piksel ↔ tahta mm dönüşümü, doğrulama (09.12: `tahta_noktalari`, `homografi_bul`, `piksel_mm`, `mm_piksel`; köşe hatası ort 0,032 mm; `adim9_homografi.py` 5 nesnenin gerçek yeri tabana oturuyor; üst yüzler yükseklik yüzünden merkezden dışa kayık → 10b'de düzelt)

### 10. Küp / silindir tespiti
- ✅ **10a** Nesneleri tahtadan ayırma (arka plan farkı / HSV) (09.12: `tespit.py` `nesne_maskesi`: S > 100 (tahta/gölge 0, masa 77, nesneler 160+), ELLIPSE 5×5 açma → kapatma; boş tahta 0 leke, nesneli 5 leke. Renkten bağımsız: şekil 10c'de, renk ton ortalamasıyla ayrı. Arka plan farkı → Vakit kalırsa)
- ✅ **10b** Kontur, alan, merkez (09.12: P1 `nesneleri_bul` findContours+moments, en az alan 300; ham hata 1,3–4,0 mm. P2 `yukseklik_duzelt` K+(xy−K)·(447−h)/447 → 0,6–2,2 mm (kalan: yan yüz merkezi içe çekiyor → aşırı düzeltme). P3 `ust_yuz_merkezi`: kontur içi VE V > 180 (üst yüz 216–222; 150'de kup2 yan yüzü giriyordu, 1,47 mm) → **0,01–0,08 mm**. `adim10_nesneler.py` üçünü yan yana yazar, `goruntuler/nesneler.png` sarı = leke, pembe = üst yüz merkezi. ⚠️ V_ESIK Gazebo ışığına göre → gerçek kamerada 8b'den sonra yeniden ayarla. h şimdilik elle → 10c sınıfından)
- ✅ **10c** Sınıflandırma (09.12): `tespit.py` `ust_yuz_maskesi` (P1 yeniden düzenleme), `en_buyuk_kontur`, `sinifla` = üst yüz alanı / minAreaRect alanı (kare ~1,00, daire π/4 ≈ 0,785, eşik 0,89; dönük kare 0°/30°/45° → 1,000/0,973/0,988), `ust_yuz_kenari_mm` (minAreaRect köşeleri homografiyle mm) + `yukseklik_tahmini` h = 447·s/(447+s) (VARSAYIM yükseklik = genişlik; hata ~0,5 mm) → `YUKSEKLIK` sözlüğüne gerek kalmadı, `renk_adi` ton ortancası (kırmızı H<10 ya da >170, mavi 95–130; ortalama DEĞİL: 1 ile 178'in ortalaması yeşil). Zor test dünyası `kol_dunya_10c.sdf` (`dunya_olustur.py` nesne başına renk + dönme; + kırmızı silindir, mavi küp, 30° dönük 25 mm küp) → `goruntuler/nesneli_10c.png`. `adim10_siniflandir.py`: **8/8 doğru** (sınıf + renk), tahmini h ile konum hatası ≤ 0,12 mm, `goruntuler/siniflandirma.png` etiketli. Sınırlama: birbirine değen nesneler tek leke olur. 🏠 gerçek kamerada V_ESIK, ton aralıkları yeniden ayarlanacak

### 11. Görev
- ⬜ **11a** Bul → git → al → kaldır → kutuya bırak (09.12: 11a-1 `tespit.py` `nesneleri_tani` ✅, 11a-2 `gorev.py` `ara_noktalar` (üstüne z70 → in z=3+h/2 → kapat → kaldır → kutuya z60 → bırak; kutular küp (80,−140), silindir (80,+140), kıskaç 85/25 VARSAYIM) + `acilara_cevir` (ya hep ya hiç) ✅; 10c dünyasında 4/8 ulaşılabilir (r ≤ ~150; 183+ mm ulaşılamaz). 11a-3 `adim11_gorev.py` kuru plan ✅ (en yakın önce, `goruntuler/gorev_plani.png` yeşil sıra no + kırmızı ✕). 11a-4 karma yürütme (kol RViz, nesne Gazebo set_pose): 4a tepsiler `kol_dunya_10c` (y=±140, gri 70×70×3; `gorev.py KUTU` ile aynı) ✅, 4b `kol_ros/gorev_dugumu.py` iskelet (görev ayrı iş parçacığında, `tani()` taze görüntü, plan log) + köprüye set_pose servisi ✅ (8 bulundu, 4 plan, 4 ulaşılamaz), 4c kolu oynat (`/joint_states` 20 Hz `tik`, smoothstep `git`; `kol_rviz.launch.py eklem_yayinci:=false`) ✅ (RViz'de 4 nesne, nesne başı ~6 s), 4d nesne taşı (set_pose; tutulan nesne `tik`'te tutma noktasına, bırakınca tepsi yuvasına) ✅ (09.12: 3 küp sağ tepside, kırmızı silindir sol tepside, 4 ulaşılamaz tahtada), 4e son kontrol (tahta sınırı içinde kalanlar) + `kol_gorev.launch.py` tek komut ✅ (09.12: "BİTTİ: 4 nesne kutuda, tahtada 4 nesne kaldı"), 4f (isteğe bağlı, kullanıcı istedi 09.12) algılanan nesneleri RViz'e `visualization_msgs/MarkerArray` olarak yayınla: renk/biçim/boyut gerçek yerinde → rapor şekli "algılanan dünya")
- ⬜ **11b** Hata durumları (ulaşılamayan, alınamayan nesne)
- ⬜ **11c** Uçtan uca test, başarı oranı ölçümü

---

## Ek katmanlar

### 12. ROS 2 (Pi'de Docker / PC)
- 🟡 **12a** Kol sürücü düğümü: komut → UART, servo açıları → **tüm** `/joint_states`
  (06.12: `kol_surucu`: `/kol/hedef` [taban, üst, tahrik, kıskaç] model ° → kuyruk → ayrı iş parçacığında `Kol.git`; hareket sırasında smoothstep tahmini ile 20 Hz `/joint_states`; ERR'de `S` ile senkron. `pi/servo_esleme.py` servo ↔ model VARSAYIM → 6a. `kol_surucu.launch.py sahte:=true` sahte STM32 + RViz ile çalıştı. Kalan 🏠: `sahte:=false port:=/dev/ttyAMA0`)
  (pasif çubuk açıları bizim ileri kinematikten; URDF'te mimic yok, kapalı zinciri biz çözüyoruz)
- 🟡 **12b** URDF + RViz: gerçek kolla birebir hareket eden model, bulunan nesneler işaretçi olarak
  - ✅ 12b-1 paket `ros2/kol_ros` (ament_python, `~/ros2_ws/src`'ye symlink)
  - ✅ 12b-2 `urdf/kol.urdf.xacro`: `cubuk` makrosu, 8 çubuk + `kiskac_ucu`; kapalı döngüler 3, R, 6'da kesik. URDF ↔ `ileri()` en fazla 0.027 mm
  - ✅ 12b-3 `eklem_yayinci`: 3 açı → `ileri()` → 9 eklem → `/joint_states` 20 Hz; kurulamayan duruş yayınlanmaz; `SignalHandlerOptions.NO` ile temiz kapanış
  - ✅ 12b-4 `launch/kol_rviz.launch.py` (robot_state_publisher + eklem_yayinci + RViz + rqt_reconfigure), `rviz/kol.rviz`; açı parametreleri `kinematik.py` sınırlarıyla → rqt kaydırıcıları. TF kıskaç ucu = `ileri()` M (06.12)
  - ⬜ 12b-5 çubuklar yerine STL parçalar
  - ⬜ bulunan nesneler işaretçi olarak (10'dan sonra)
- ⬜ **12c** IK servisi (adım 7 modülünü içe aktarır) + kamera ve tespit düğümleri, TF ağacı
- ⬜ **12d** `al_birak` action sunucusu, launch dosyası, rosbag ile kayıt

### 13. Reinforcement Learning deneyi (PC, donanım gerekmez; adım 5'ten sonra yapılabilir)
- ✅ **13a** Gymnasium ortamı (önce kendi ileri kinematiğimizle, istenirse MuJoCo) — 07.12 öne çekildi: `rl/kol_ortam.py` P1 (sabitler, uzaylar) ✅, P2 reset/gözlem ✅, P3 step/ödül ✅ (check_env OK), P4 `rl/adim13_rastgele.py` rastgele ajan ✅ (07.12: 0/100 başarı, son mesafe ort. 156,6 mm, toplam ödül ort. -1,87 → PPO kıyas taban çizgisi). Ön deneme (benim taslağım): 34k adım/s, rastgele ajan 0/50; PPO 600k adımda (4 dk) 92/100 başarı, medyan 2,6 mm
  - Gözlem: hedef (x, y, z), eklem açıları, uç–hedef farkı
  - Eylem: Δtaban, Δomuz, Δdirsek (adım başına ±3°)
  - Ödül: yaklaşınca +, 3 mm altında bonus, sınır / geçersiz bölgede ceza
- ✅ **13b** PPO eğitimi (stable-baselines3), öğrenme eğrisi (TensorBoard) — 08.12: 600k adım, sınama 93/100 (rastgele 0/100), ort. son mesafe 2,7 mm, ort. 44 adım; başarısızlar çalışma alanı kenarında (tabana çok yakın hedefler) ya da 3-3,6 mm ile eşiği kaçıranlar
- ⬜ **13c** RL vs IK karşılaştırması (500 hedef): doğruluk (mm), başarı oranı, süre,
  ulaşılamayan hedefte davranış, yol düzgünlüğü, kalibrasyon gürültüsüne dayanıklılık;
  isteğe bağlı birkaç hedef gerçek kolda

### 14. En hızlı dizme: 3'er katlı kuleler (11'den sonra, 12'den önce)
Hedef: nesneleri al, başka yerde **sıra hâlinde 3'er katlı kuleler** yap, en kısa sürede.
Kaynak önce dağınık (birbirine değmeyen), sonra 3'er katlı kuleler (kat sayısı bilinir; kamera derinlik görmez → z hesaplanır, en üstten başlanır).
- ⬜ **14a** Hedef yerleri: sıra boyunca kule (x, y); kat k için z = taban + k·küp boyu;
  en üst kat erişim alanında mı (adım 7 IK), kıskaç açıklığı küpe yetiyor mu
- ⬜ **14b** Sıra optimizasyonu 💻: hangi küp → hangi kule/kat, hangi sırayla;
  kısıt: kule alttan dolar, kaynak kule üstten boşalır; "en yakın" kuralı vs kısıtlı tam arama (5–9 küp)
- ⬜ **14c** Mesafeye göre hareket süresi (sabit 1000 ms yerine)
- ⬜ **14d** Kule bırakma hassasiyeti 🏠: hız ↑ → sallanma ↑ → devrilme; devirmeyen en yüksek hızı bul
- ⬜ **14e** Ölçüm: rastgele sıra vs en iyi sıra süresi, devrilen kule sayısı, başarı oranı

### 15. Mobil taban: kol + küçük tekerlekli taban (09.12 fikri; 11 bittikten sonra, önce 💻 simülasyon)
Hedef: kol küçük, ayrı bir diferansiyel sürüşlü tabanın üstünde (valiz şasisi DEĞİL); yerdeki nesnelere gidip alır, kutuya taşır.
Akış: **yaklaş → dur → bak → al** (odometri cm hatalı, kol erişimi 58–177 mm → son konumu kamera düzeltir).
- ⬜ **15a** 💻 Gazebo: kol URDF'ini küçük DiffDrive tabana bağla (Valiz2'deki DiffDrive/köprü yapısı örnek), `/cmd_vel`, `/odom`
  - ⚠️ Kolun en alçak erişimi tabanından ~15 mm aşağısı (5d: M z −15..217) → kol tabanı yerden en fazla ~20–25 mm yüksekte olmalı (şasinin önünde alçak bir kat / oyuk); yoksa yerdeki küpe uzanamaz
- ⬜ **15b** 💻 Kamera: şasinin arkasında direk, ~200–250 mm yükseklik, 45–60° aşağı eğik, kolun önündeki zemine (~50–300 mm) bakar. Bakarken kol yana "park" duruşunda (görüşü kapatmasın). Homografi: tahta zeminde, kol tabanına göre bilinen yerde → çıktı doğrudan kol koordinatı (9a–9b kodu aynen). Paralaks formülü eğik kamerada da geçerli, K = kamera merkezinin zemindeki dik izdüşümü (görüntü merkezi DEĞİL), HC = kamera yüksekliği. Deney: eğim 30/45/60° → mesafeye göre mm hatası. Pi 5'te 2 kamera girişi var: gerekirse 2. kamera ileriye (arama)
- ⬜ **15c** 💻 Yaklaşma: uzaktan nesneyi gör → dön/ilerle → erişim alanına girince dur (basit P denetleyici; Nav2 gerekirse sonra)
- ⬜ **15d** 💻 Uçtan uca simülasyon: yerdeki nesneleri topla → kutuya götür; başarı oranı, süre
- ⬜ **15f** 💻 Basit engelden kaçınma (09.12 kullanıcı fikri): önde 2–3 mesafe sensörü (sim: gpu_lidar ışını / ray; gerçek: VL53L0X ToF ya da HC-SR04), önce kural tabanlı (engel yakınsa dur → boş tarafa dön → hedefe yeniden yönel), istenirse Nav2 (Valiz2'de kurulu). Engel ile alınacak nesneyi ayırma: nesne renkli (S eşiği), engel değil / ya da yükseklik. Ölçüm: engelli dünyada başarı oranı, çarpma sayısı
- ⬜ **15e** 🏠 Donanım (vakit kalırsa): küçük 2WD şasi + enkoderli motor; STM32 TIM2/TIM5 enkoder modu, TIM3/TIM4 motor PWM, yeni komut `V,sol,sag`; servolara AYRI 5 V regülatör (motor akımı servo hattını düşürmesin), ortak GND
- Şasi (09.12): REX tarzı 4WD iki katlı akrilik şasi KİTİ (kollu hazır ürün değil, kol bizimki). 4WD = skid steer → dönüşte odometri hatası büyük, son konumu kamera düzelttiği için sorun değil (raporda belirt). TT motorlar enkodersiz → en az 2 enkoderli motor ya da optik disk
- Kol yüksekliği B planı (kullanıcı kararı 09.12): kol alçağa monte edilemezse nesneler yerde değil **alçak yükseltilerin üstünde** durur; raporda kolun erişim sınırı olarak 5d çalışma alanı haritasıyla gerekçelendirilir
- Açık sorular: motor/sürücü/batarya seçimi; Pi + kamera tabana mı, kabloyla mı
- **Kol: EEZYbotARM MK2** (10.12 kararı; MK1'in SG90'ları zorlanıyor). STL'ler `Downloads\EBAmk2_*.STL`, ölçüler: 1-5 135.1, 1-V 57.5, V-R 135, R-5 57, 5-7 147, 2-3 135, 4-6 147, üçgen 71/43/43, 6-7 18.1; easyEEZYbotARM: L1 92, L4 87, q2 39..120. Servo: 3× MG996R 180° (1 var, +2 alınacak) + SG90 kıskaç, servolara ayrı 5–6 V ≥5 A regülatör. Taban dişli oranı ~1:2 → 180° servo ile ±45° yeter (360° sürekli servo YOK: konum kontrolü yok; tam tur → Vakit kalırsa)
  - Yerleşim: **kol şasinin arkasında öne bakar, sepet ortada (kol ekseninden 150–200 mm, kenarı ≤40–50 mm), küp önde yerde**; şasi ≥ ~25×20 cm, yerden 30 mm; batarya önde/altta (karşı ağırlık); kamera direği yanda-arkada
  - Erişim (`pi/adim15_mk2_erisim.py`, `goruntuler/mk2_erisim.png`): standart kıskaçla yerdeki küpe ulaşamaz → **aşağı L ara parçası** (CLAW STD INTERFACE 22×25 mm, Ø3,2) ile tutma noktası ~80 mm aşağı (güvenli seçim; geniş sınırla 60 yeter, kütüphane sınırıyla ~80 gerekir). Gerçek eklem sınırları MK2 basılınca ölçülecek
  - Renk: kol mat gri (S düşük → nesne maskesine girmez), nesneler doygun renk
- ⬜ **15g** 🏠 **AS5600 taban açı sensörü** (10.12 kararı): manyetik enkoder (I2C, 12 bit) taban dişlisinin eksenine, mıknatıs gövdeye. STM32 I2C1'den okur, yeni komut/alan (S cevabına ölçülen taban açısı). Kullanım: komut açısı vs ölçülen açı → yük altında taban hatası, geri boşluk (backlash), adım cevabı grafikleri (rapora kontrol bölümü); istenirse basit düzeltme (ölçülen hataya göre hedefi kaydır). ~1 gün. İleride 360° tabanın (Vakit kalırsa) geri besleme sensörü de bu olur

---

## 🔀 Sıra değişikliği (06.12.2026): önce simülasyon, sonra gerçek kol

Kol evde, kullanıcı dışarıda. Valiz2'deki gibi ROS 2 + Gazebo'da her şeyi kurup gerçek kolda sonra test etmeye karar verildi.
`kinematik.py` gibi saf fonksiyonlar simülasyonda ve gerçek kolda AYNEN kullanılır; eve gidince kalan: kalibrasyon (6) + sahte kol yerine gerçek kolu bağlamak.

| Sıra | Adım | Nerede |
|---|---|---|
| 1 | 7b 3B ters kinematik | 💻 |
| 2 | 12b URDF + RViz (STL'lerle 3B model; URDF kapalı zinciri taşımaz → gerçek eklemler taban/üst kol/ön kol, pasif çubuk açıları `ileri()`'den) | 💻 |
| 3 | 12a sürücü düğümü + sahte STM32 (son test 🏠) | 💻 |
| 4 | Gazebo dünyası: masa, satranç tahtası, küp/silindir, tepe kamerası (fizik yerine konum kontrolü; tutma için DetachableJoint)  ✅ S-1/S-2 (06.12): `worlds/dunya_olustur.py` → `kol_dunya.sdf` (8×8, 25 mm kare, X0 45 mm, kamera 45 cm/66°/1280×720, 3 kırmızı küp 20/30 mm + 2 mavi silindir Ø30; VARSAYIM ölçüler), `kol_gazebo.launch.py` (gz sim ExecuteProcess, `arayuz:=false` → -s, köprü /clock /kamera, rqt_image_view). S-3 kolu Gazebo'ya koymak 11'den önce |
| 5 | 9–10 homografi + tespit, Gazebo görüntüsüyle (gerçek fotoğraflarla eşik ayarı 🏠) | 💻 |
| 6 | 11 + 12c–12d görev, IK servisi, `al_birak` action, Gazebo'da uçtan uca | 💻 |
| 🏠 | Eve gidince: 3d, 4, **6 kalibrasyon** (1-5, 2-3, 6-7, P1, P2, tabla yatay açısı, servo↔model, açı sınırları), 7c, 8, gerçek kolda 11 ve 14d | 🏠 |

Hocaya söylenecek: "önce simülasyonda geliştirip sonra gerçek donanıma aktardık."

## 📅 Dönem sonu planı (07.12.2026 belirlendi): bu hafta + 5 hafta × 4 gün

Kullanıcı haftaya (14.12) eve gidiyor → kol haftası 1. hafta. Kalan iş tahmini: 💻 ~13 gün, 🏠 ~8,5 gün (sıkışırsa ilk kesilecek: 13 RL).

| Hafta | Odak | Hedef |
|---|---|---|
| Bu hafta (07–13.12) | 9a, 9b, 10a–10c 💻 (Gazebo görüntüleriyle) | Kamera küp/silindiri mm cinsinden buluyor |
| 1 (14–20.12) 🏠 | 3d/12a gerçek test, 4a–4b, 6a–6c, 7c + tahta boyutu kararı, 8a–8b, 9–10 gerçek kamerayla ayar | Gerçek kol + kamera kalibre |
| 2 | 11a–11c (gerçek kol), S-3 kol Gazebo'da, 12c–12d | **Kol tahtayı kendi kendine temizliyor** (asıl görev) |
| 3 | 14a–14e kule dizme | Hızlı dizme + ölçüm |
| 4 | 13a–13c RL | RL vs IK karşılaştırması |
| 5 | Rapor sonuçları, README, video, yedek gün | Teslime hazır |

## 🗓️ Hafta sonu planı (09.12 kararı): kol + Pi + STM32 elde, kamera pazartesi

- **Per–Cum 💻:** 11a-4 simülasyon görevi bitsin; adım 4 klavye kumandası sahte STM32 ile hazırlansın (6a'da araç olarak)
- **Cumartesi 🏠:** 3d gerçek UART (`/dev/ttyAMA0`), **6a** servo ↔ model eşlemesi + yeni servo sınırları (11a bulgusu). Küçük adımlar, servo zorlanırsa fişi çek
- **Pazar 🏠:** kumpas ölçümleri (1-5, 2-3, 6-7, P1, P2, tabla yatay), 6b kıskaç açısı ↔ açıklık, 6c taban sıfırı, 7c kağıttaki bilinen noktalara git + cetvelle hata
- **Telefon ön denemesi (isteğe bağlı):** telefon sabit + tepeden dik, boş ve nesneli tahta fotoğrafı, yükseklik cetvelle; S/V/ton eşikleri gerçek ışıkta. Kamera kalibrasyonu yerine geçmez
- **Zemin (09.12):** gerçek masa kahverengi ahşap → doygunluğu S>100 olabilir (sim masası 77), tonu kırmızıya yakın. Telefonla boş masa fotoğrafı → S ölç; öneri her durumda altına beyaz karton / A3. Satranç tahtası sadece kalibrasyon (H) + test için gerçek konum; H zemin düzlemi için geçerli, kamera/masa oynamazsa tahta kaldırılabilir
- **Pazartesi 🏠:** 8a–8b Camera Module 3, 9–10 gerçek görüntüde
- **3B baskı nesneleri (sim ile aynı):** küp 20 ×2 kırmızı, 25 ×1 kırmızı, 30 ×1 kırmızı + ×1 mavi; silindir Ø30×30 ×2 mavi + ×1 kırmızı; tepsi 70×70×3 (+5 mm kenar) ×2 gri/beyaz/siyah. %10–15 doluluk (SG90 zayıf), mat PLA (parlama üst yüz maskesini bozar), beyaz/siyah/gri nesne YOK. Önce 20 ve 30 mm küp: kıskaç 30'u alamazsa 25'e in, sim dünyasını güncelle. İsteğe bağlı kamera tutucu (~45 cm)

## ➕ Vakit kalırsa (öncelik sırasıyla)

1. **Ölçüm/değerlendirme (rapor için şart):** 50 al-bırak denemesi başarı oranı + hata nedenleri, kamera→kol konum hatası (mm, bölge bölge), tahta temizleme süresi, simülasyon vs gerçek karşılaştırması
2. **Renge göre ayıklama:** kırmızı küpler bir kutuya, mavi silindirler diğerine (~1–2 gün)
- **Renksiz nesneler için arka plan farkı** (09.12): |nesneli − boş tahta| ile siyah/beyaz/gri küpleri de bulmak (S eşiği bunları göremez). Sorunlar ve çözümler: aynı renkli karede delik → morfolojik kapatma ya da tek renk çalışma yüzeyi; gölge → sadece V düştüyse at; ışık değişimi → her görevden önce boş tahtayı yeniden çek + 8b kilidi. S eşiğiyle birlikte (VEYA) kullanılabilir. Gazebo'da siyah küple sına.
3. **Dijital ikiz:** gerçek kol hareket ederken RViz/Gazebo modeli canlı takip (~1 gün, 12a joint_states hazır)
4. **Tıkla-al arayüzü:** kamera görüntüsünde nesneye tıkla → kol alır (~2–3 gün)
5. **Görüntüyle düzeltme (kapalı döngü):** yaklaşınca kamerayla hatayı ölç, düzelt (~2–3 gün)
6. **Kolun kendisi Gazebo'da (09.12):** kapalı zincir URDF'te kesik → fizikte pasif çubuklar sallanır. Çözüm: kol modelinde yerçekimi kapalı + 9 eklemin hepsi JointPositionController ile `ileri()` açılarına sürülür; tutma DetachableJoint. ~1–2 gün. 11a-4'te kol RViz'de, nesneler Gazebo'da set_pose ile (karma)
7. **360° taban (10.12):** tam tur dönen taban. Önerilen yol: NEMA17 step + TMC2209 + homing anahtarı (12 V), MK2 tabanına yeni montaj/dişli; alternatif sürekli servo + AS5600 (15g) + PID. Kablolar sarılmasın diye yazılımda ±180° sınır (ya da slip ring). Görev bunu gerektirmiyor (yerleşimde ±45° yeter); kontrol mühendisliği katkısı için. ~1–2+ hafta
8. **Humanoid (ayrı proje, sadece simülasyon):** asıl görev + ölçümler bittikten sonra; 13 RL'nin devamı olarak yürüme/denge öğretme. Bitirmeye karışmaz, portfolyo projesi
- Önerilmez: MoveIt 2 (kapalı döngülü paralel kolu iyi desteklemiyor)

## Takvim (27.11.2026'dan itibaren, ~26 hafta)

| Dönem | Süre | Adımlar | Sonunda |
|---|---|---|---|
| Bu dönem | 6,5 hafta | 1–7 (STM32, kumanda, kinematik, kalibrasyon, IK) + yedek pay | "Şu noktaya git" deyince kol gidiyor |
| Ara (kol evde, her şey var) | 4 hafta | 8–11 (kamera, homografi, tespit, görev); hafif tempo | Kol tahtayı kendi kendine temizliyor |
| Yeni dönem | 16 hafta | 14 en hızlı dizme (~2 hafta) → 12 ROS 2 → 13 RL → hocanın eklemeleri → rapor, testler, sunum | Proje teslimi |

Hocayla bu dönem içinde bir kez planı konuş (beklenti, ara rapor, ROS/RL kabulü).

### Boş dönem planı 03.12 – 05.01 (29.11 belirlendi) · haftada 4 gün, günde 1–2 parça · 🏠 kol/kamera gerekli · 💻 sadece bilgisayar

| Hafta | Tarih | Parçalar | Sonunda |
|---|---|---|---|
| 1 | 03.12 – 06.12 | 3d 🏠 · 4a 🏠 · 4b 🏠 | Kol klavyeyle oynuyor, duruş kaydı var |
| 2 | 07.12 – 13.12 | 5a · 5b · 5c · 5d 💻 (hızlı, eski koddan biliniyor) · 6a · 6b · 6c 🏠 | İleri kinematik + kalibrasyon tamam |
| 3 | 14.12 – 20.12 | 7a 💻 (2–3 gün) · 7b 💻 · 7c 💻+🏠 | "Şu noktaya git" → kol gider |
| 4 | 21.12 – 27.12 | 8a 🏠 · 8b 🏠 · 9a 🏠 · 9b 🏠 · 10a 💻 · 10b 💻 | Kamera tahtayı mm cinsinden görüyor |
| 5 | 28.12 – 05.01 | 10c 💻 · 11a 🏠 · 11b 🏠 · 11c 🏠 | Kol tahtayı kendi kendine temizliyor |

Not: İleri kinematik (5) eski projeden biliniyor → hızlı geçilir. Asıl zaman 7a (ters kinematik) için ayrıldı. 9–10 için kamera fotoğrafları evde çekilirse işleme kodu dışarıda (💻) yazılabilir. Geride kalınırsa 11 ara döneme kayar; öne geçilirse 14 başlar (14b 💻 her zaman öne alınabilir: 5'ten sonra laptopta yazılır).

---

## Sonra bakılacaklar (planda yok)
- MoveIt kinematik eklentisi (C++), çarpışma kontrollü yol planlama

### Görev fikirleri (11'den sonra, hepsi "bul → al → bırak" üstüne kural)
**Kolay**
- Ayıklama: küp → sol kutu, silindir → sağ kutu (istenirse renge göre)
- Dizme: nesneleri tahtada sıraya dizme (ör. boyuta göre soldan sağa)
- Öğret-tekrarla: klavyeyle pozları kaydet, sırayla oynat (servo konum bildirmez → elle gezdirme yok)
- Tahta boşaltma sayacı: kaç nesne aldı, kaç başarısız, ekrana/dosyaya yaz

**Orta**
- Göreceli yerleştirme: "küpü silindirin yanına/önüne koy"
- Üst üste koyma (kule): her katta z += küp boyu; kalibrasyon testi
- Bırakmadan sonra bak: kamera kontrol eder, yanlışsa düzeltir (kapalı döngü)
- Yeri değişen nesne: alırken kamera tekrar bakar, nesne kaydıysa hedefi günceller
- Kıskaç tuttu mu kontrolü: kaldırdıktan sonra kamera nesne tahtada kaldı mı bakar

**Büyük / gösterişli**
- XOX oynama: kamera hamleni görür, kol taşını koyar
- Yazılı/sesli komut: "kırmızı küpü sağ kutuya koy" → komut çevirici (kelime ayrıştırıcı veya dil modeli)
- Telefondan tıkla-git: Pi'de web sayfası, kamera görüntüsüne dokun → kol gider (homografi 9)
- Kalemle çizme: düz çizgi / kare / harf; IK + doğrusal ara noktalar
- Taşıma bandı benzeri: elle kaydırılan nesneyi hareket hâlinde yakalama

(En hızlı dizme fikri 29.11'de plana alındı → adım 14.)

---

Toplam: 14 adım, yaklaşık 45 parça.

---

## Notlar

- **29.11 PCA9685 → STM32 TIM1 PWM:** PCA kanalları arızalandı (Arduino testinde servolar + adaptör sağlam çıktı). TIM1 CH1–4 = PE9 taban, PE11 omuz, PE13 dirsek, PE14 kıskaç; PSC 167, ARR 19999 → CCR = µs (500–2500). `servo_pwm.c/.h` yeni alt katman; `kol.c` sadece 4 satır değişti; `pca9685.c` projede duruyor. Servolar 5 V adaptörden, GND ortak. Kıskaç sınırı 25–85.
- Eklem isimleri yanıltıcı (eski projeden): kanal 2 "DIRSEK" aslında **üst kolu (1→5)** öne/arkaya yatırır,
  kanal 1 "OMUZ" tahrik çubuğuyla **ön kolu (5→7)** yukarı/aşağı eğer. Resim: `kol_eklemleri.png`.
  5a'da enum'u `UST_KOL` / `ON_KOL` olarak yeniden adlandır (sınır tablosu dahil).
- Adım 3'te: `kol_git`'e en yüksek hız sınırı (ör. 30°/s) → süre mesafeye göre kendiliğinden uzar.
- 28.11: Kolun STL'leri `cad/stl/` (kaynak: Downloads\Robotics Hand_part1.zip, 13 parça). EEZYbotARM MK1 ile aynı tasarım:
  vertical_drive_arm, link, horizontal_arm, triangular_link, basement, claw_support, right_finger referans STL'lerle
  bayt boyutu birebir aynı; forward_drive_arm, left_finger, rotating_base farklı sürüm; drive_gear, base_support,
  servo_plate ek parça. Delik merkezleri: horizontal_arm 35 + 80 = 115 mm, link 80 mm → elle ölçülen
  R-5 35 / 5-7 80 / R-7 115 / 4-6 80 ile 0,03 mm içinde aynı. Kullanım: 5. adımda uzunlukları doğrulama, 12. adımda URDF mesh.
  triangular_link delikleri 40,01 / 19,97 / 46,26 mm (ölçüm 3-5 40, 4-5 20, 3-4 47). vertical_drive_arm 34,99 mm.
  forward_drive_arm (92,5 mm, kavisli): 13 mm'lik iki göbek deliği (14,8 mm arayla) + uçta 5,8 mm; ana kol 1-5 (77/83 mm)
  eşleşmesi henüz çıkmadı → 5. adımda 3B kesitle incelenecek. Downloads'taki "part1 (1).zip" aynı içerik (part2 yok).
- 29.11: Baskı dosyası `cad/baski_3mf/` (Downloads\c330a87b...3mf, Creality Print, 3 tabla, 150,6 g). 13 nesnenin 13'ü `cad/stl/` ile
  boyut+hacim birebir aynı → basılan kol tam bu STL seti. Kaynak sayfa: crealitycloud.com "Robotics Hand" (model 96293894,
  yükleyen user6153505740, lisans CC BY 4.0, sayfada EEZYbotARM atfı yok ama 7 dosya EEZYbotARM MK1 ile aynı).
  Raporda iki kaynağa da atıf ver. Sette ayrı bir "ana kol" yok → ana kol büyük ihtimalle forward_drive_arm (5. adımda doğrula).
