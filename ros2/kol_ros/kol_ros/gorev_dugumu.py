"""Adım 11a-4: görev düğümü (simülasyon). Kamera -> tanı -> planla -> kolu RViz'de oynat, nesneyi Gazebo'da taşı."""
import math
import os
import sys
import threading
import time

import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros_gz_interfaces.srv import SetEntityPose
from sensor_msgs.msg import Image, JointState

# pi/ klasörü: bu dosyanın gerçek yerinden (kısayolları çözerek) 3 klasör yukarısı RobotKol2
_KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(_KOK, "pi"))
sys.path.insert(0, os.path.join(_KOK, "ros2", "kol_ros", "worlds"))
import cv2  # noqa: E402
import gorev  # noqa: E402
import kinematik as k  # noqa: E402
from dunya_olustur import KUTULAR, NESNELER_10C, kare_merkezi  # noqa: E402  (SADECE simülasyon: Gazebo adları)
from homografi import homografi_bul, kose_bul, tahta_noktalari  # noqa: E402
from tespit import nesneleri_tani  # noqa: E402
from kol_ros.eklem_yayinci import EKLEMLER, eklem_acilari  # noqa: E402

HZ = 20                                          # yayın sıklığı (STM32 rampası da 20 ms adımlı)
ADIM_SURESI = 1.0                                # bir ara noktadan diğerine (s)
EV = [0.0, 90.0, 180.0, gorev.KISKAC_ACIK]       # taban, ust, tahrik, kiskac (model derecesi)
YUVALAR = [(-17, -17), (17, -17), (-17, 17), (17, 17)]   # tepsideki 4 yer (mm, tepsi merkezine göre)
TAHTA_X, TAHTA_Y = (45.0, 245.0), (-100.0, 100.0)   # tahtanın sınırları (mm): 8 kare × 25 mm

class GorevDugumu(Node):
    def __init__(self):
        super().__init__("gorev_dugumu")
        self.bos_tahta = self.declare_parameter("bos_tahta", os.path.join(_KOK, "goruntuler", "bos_tahta.png")).value
        self.kopru = CvBridge()
        self.goruntu = None
        self.create_subscription(Image, "kamera", self.goruntu_geldi, 1)
        self.aci = list(EV)
        self.tutulan = None                                 # kıskaçtaki nesnenin Gazebo adı
        self.dolu = {ad: 0 for ad, _, _ in KUTULAR}         # her tepside kaç nesne var
        self.konum = self.create_client(SetEntityPose, "/world/kol_dunya/set_pose")
        self.yayin = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(1.0 / HZ, self.tik)
        threading.Thread(target=self.gorev, daemon=True).start()

    def goruntu_geldi(self, msg):
        self.goruntu = self.kopru.imgmsg_to_cv2(msg, desired_encoding="bgr8")

    def tik(self):
        """20 Hz: kolun şu anki açılarını RViz'e yayınla."""
        q = eklem_acilari(*self.aci[:3])
        if q is None:
            return
        m = JointState()
        m.header.stamp = self.get_clock().now().to_msg()
        m.name, m.position = EKLEMLER, q
        self.yayin.publish(m)
        if self.tutulan:
            x, y, z = k.tutma_noktasi_3b(*self.aci[:3])
            self.koy(self.tutulan, x, y, z)

    def git(self, hedef):
        """Şu anki açılardan hedefe ADIM_SURESI'nde, smoothstep ile (STM32'deki rampa gibi)."""
        bas, adim = list(self.aci), int(ADIM_SURESI * HZ)
        for i in range(1, adim + 1):
            t = i / adim
            s = t * t * (3 - 2 * t)
            self.aci = [b + (h - b) * s for b, h in zip(bas, hedef)]
            time.sleep(1.0 / HZ)

    def koy(self, ad, x, y, z):
        """Gazebo'da nesneyi (x, y, z) mm'ye koy; cevabı beklemeden."""
        r = SetEntityPose.Request()
        r.entity.name, r.entity.type = ad, 2               # 2 = MODEL
        r.pose.position.x, r.pose.position.y, r.pose.position.z = x / 1000, y / 1000, z / 1000
        self.konum.call_async(r)

    def gazebo_adi(self, xy):
        """SADECE simülasyon: kameranın bulduğu yere en yakın Gazebo nesnesinin adı."""
        def uzaklik(n):
            x, y = kare_merkezi(n[3], n[4])
            return math.hypot(x * 1000 - xy[0], y * 1000 - xy[1])
        return min(NESNELER_10C, key=uzaklik)[0]

    def tepsiye_koy(self, ad, n):
        """Bırakılan nesneyi tepsinin sıradaki boş yuvasına koy."""
        kutu = f"{n['sinif']}_kutusu"
        _, kx, ky = next(t for t in KUTULAR if t[0] == kutu)
        dx, dy = YUVALAR[self.dolu[kutu] % len(YUVALAR)]
        self.dolu[kutu] += 1
        self.koy(ad, kx * 1000 + dx, ky * 1000 + dy, gorev.TAHTA_KALINLIK + n["h"] / 2)

    def tani(self):
        """Taze bir kamera görüntüsü bekler, içindeki nesneleri tanır."""
        self.goruntu = None
        while self.goruntu is None:
            time.sleep(0.1)
        return nesneleri_tani(self.goruntu, self.H)


    def gorev(self):
        while not self.konum.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("set_pose servisi bekleniyor...")
        self.H = homografi_bul(kose_bul(cv2.imread(self.bos_tahta)), tahta_noktalari())
        nesneler = sorted(self.tani(), key=lambda n: math.hypot(*n["xy"]))   # tabana en yakın önce
        self.get_logger().info(f"{len(nesneler)} nesne bulundu")
        sira = 0
        for n in nesneler:
            ad = f"{n['renk']} {n['sinif']} ({n['xy'][0]:.0f}, {n['xy'][1]:.0f})"
            plan = gorev.acilara_cevir(gorev.ara_noktalar(n))
            if plan is None:
                self.get_logger().warn(f"ULAŞILAMAZ: {ad}")
                continue
            sira += 1
            self.get_logger().info(f"{sira}. {ad} -> {n['sinif']} kutusu")
            gz = self.gazebo_adi(n["xy"])
            for adim, hedef in plan:
                self.git(list(hedef))
                if adim == "kapat":
                    self.tutulan = gz
                elif adim == "birak":
                    self.tutulan = None
                    self.tepsiye_koy(gz, n)
        self.git(EV)
        kalan = [n for n in self.tani()
                 if TAHTA_X[0] < n["xy"][0] < TAHTA_X[1] and TAHTA_Y[0] < n["xy"][1] < TAHTA_Y[1]]
        self.get_logger().info(f"BİTTİ: {sira} nesne kutuda, tahtada {len(kalan)} nesne kaldı: "
                               + ", ".join(f"{n['renk']} {n['sinif']}" for n in kalan))


def main():
    rclpy.init()
    dugum = GorevDugumu()
    try:
        rclpy.spin(dugum)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()
